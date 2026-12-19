"""
ChaseNet - Road Safety Network for Road Safety
Single-file Streamlit dashboard. All data is dummy data, no database needed.

Run:
    pip install streamlit          # 1.39 or newer recommended
    streamlit run app.py

Optional: add .streamlit/config.toml with
    [theme]
    base = "dark"
so Streamlit's own toasts and menus match the dark dashboard.

The map uses Leaflet + CARTO dark tiles, so the browser needs internet access.
"""

import html as _html
import json
import re

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="ChaseNet - Rotating Camera Network",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Constants and dummy data
# ----------------------------------------------------------------------------
PLATE = "TN 38 AB 1234"
J1 = (11.0168, 76.9558)  # Junction 1
J2 = (11.0768, 76.9558)  # Junction 2, 10 km north
T3 = (11.1368, 76.9558)  # Tollgate 3, 18 km north

PAGES = ["Live Map Dashboard", "Violations List", "Search Plate", "Police Alerts"]

VIOLATION_KEYS = ("plate", "vehicle", "violation", "speed", "location", "time", "status", "fine", "pay")
VIOLATIONS_SEED = [
    ("TN 38 AB 1234", "Two Wheeler", "Overspeeding", "92 kmph (Limit 60)", "Junction 1", "2:14 PM", "Alert Sent to Junction 2", "₹2000", "Pending"),
    ("KA 05 MN 8890", "Four Wheeler (Small)", "Red Light Jump", "-", "Junction 2", "2:09 PM", "Fine Sent", "₹1000", "Paid"),
    ("TN 10 CD 1122", "Three Wheeler", "Overspeeding", "88 kmph (Limit 60)", "Tollgate 3", "2:01 PM", "Caught at Tollgate", "₹2000", "Pending"),
    ("TN 42 XY 7788", "Heavy Vehicle", "Overspeeding", "105 kmph (Limit 80)", "Junction 1", "1:48 PM", "Alert Sent", "₹5000", "Pending"),
    ("KL 07 AK 3344", "Two Wheeler", "Wrong Side", "-", "Junction 2", "1:32 PM", "Fine Sent", "₹2000", "Paid"),
    ("TN 37 BF 9901", "Four Wheeler (Small)", "Overspeeding", "78 kmph", "Junction 1", "1:15 PM", "Fine Sent", "₹1000", "Pending"),
    ("TN 38 CJ 2210", "Three Wheeler", "Red Light Jump", "-", "Tollgate 3", "12:58 PM", "Paid", "₹1000", "Paid"),
    ("KA 01 AB 5566", "Heavy Vehicle", "Overspeeding", "95 kmph", "Junction 1", "12:40 PM", "Alert Sent", "₹2000", "Pending"),
    ("TN 33 DE 4455", "Two Wheeler", "Overspeeding", "82 kmph", "Junction 2", "12:22 PM", "Caught", "₹2000", "Paid"),
    ("TN 39 GH 6677", "Four Wheeler (Small)", "Wrong Side", "-", "Junction 1", "12:05 PM", "Fine Sent", "₹1000", "Paid"),
]

FEED_SEED = [
    {"time": "2:14 PM", "plate": "TN 38 AB 1234", "text": "Overspeed 92 kmph - Junction 1", "note": "Alert sent to Junction 2", "tone": "red"},
    {"time": "2:09 PM", "plate": "KA 05 MN 8890", "text": "Red Light Jump - Junction 2", "note": "", "tone": "red"},
    {"time": "2:01 PM", "plate": "TN 10 CD 1122", "text": "Overspeed 88 kmph - Tollgate 3", "note": "", "tone": "yellow"},
    {"time": "1:48 PM", "plate": "TN 42 XY 7788", "text": "Overspeed 105 kmph - Junction 1", "note": "", "tone": "yellow"},
    {"time": "1:32 PM", "plate": "KL 07 AK 3344", "text": "Wrong Side - Junction 2", "note": "", "tone": "red"},
]

SEARCH_HISTORY = [
    {"when": "19 Dec, 2:14 PM", "what": "Overspeed - Junction 1", "fine": "₹2000", "pay": "Pending"},
    {"when": "12 Dec, 11:20 AM", "what": "Red Light - Junction 2", "fine": "₹1000", "pay": "Paid"},
    {"when": "05 Dec, 9:05 AM", "what": "Overspeed - Tollgate 3", "fine": "₹2000", "pay": "Paid"},
]

# ----------------------------------------------------------------------------
# Styling
# ----------------------------------------------------------------------------
CSS = """
<style>
input { color: #000000 !important; }
div[data-testid="stTextInput"] input { color: #000000 !important; -webkit-text-fill-color: #000000 !important; }
div[data-testid="stTextInput"] input::placeholder { color: #888888 !important; }
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:wght@500;600;700&display=swap');

:root{
  --bg:#0B1220; --side:#0E1626; --card:#1A2333; --card-2:#222E43; --line:#2B374C;
  --red:#FF3B30; --green:#00C853; --yellow:#FFC107;
  --text:#E8ECF4; --muted:#8E9AB1;
}

html, body, .stApp, [data-testid="stAppViewContainer"]{
  background:var(--bg) !important; color:var(--text);
  font-family:'Barlow', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
[data-testid="stHeader"]{background:transparent;}
#MainMenu, footer{visibility:hidden;}
.block-container{padding-top:2.2rem; padding-bottom:3rem; max-width:1500px;}
iframe{border-radius:10px; border:1px solid var(--line) !important;}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"]{background:var(--side) !important; border-right:1px solid var(--line);}
[data-testid="stSidebarUserContent"]{padding-top:1.2rem;}
.brand{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:2.8rem; line-height:1; color:#fff;}
.brand-sub{color:var(--muted); font-size:.98rem; margin:.3rem 0 1.5rem;}
.sys{color:var(--muted); font-size:.9rem; margin-top:1rem;}
.sys-dot{color:var(--green); animation:soft 2.4s ease-in-out infinite;}

/* ---------- buttons ---------- */
.stButton button, [data-testid="stFormSubmitButton"] button, .stFormSubmitButton button{
  width:100%; min-height:2.9rem; border-radius:8px; border:1px solid var(--line);
  background:var(--card-2); color:var(--text);
  font-family:'Barlow',sans-serif; font-weight:600; font-size:.98rem;
}
.stButton button p, [data-testid="stFormSubmitButton"] button p{color:inherit; font-weight:inherit;}
.stButton button:hover{border-color:#5A6B8A; color:#fff; background:#2A3850;}
.stButton button:disabled{opacity:.38; cursor:not-allowed;}
.stButton button[kind="primary"], .stButton button[data-testid="stBaseButton-primary"],
[data-testid="stFormSubmitButton"] button, .stFormSubmitButton button{
  background:var(--red); border-color:var(--red); color:#fff;
}

[data-testid="stSidebar"] .stButton button{
  justify-content:flex-start; text-align:left; background:transparent;
  border:1px solid transparent; color:#B7C1D6; min-height:2.8rem; padding-left:1rem;
}
[data-testid="stSidebar"] .stButton button > div{justify-content:flex-start; width:100%;}
[data-testid="stSidebar"] .stButton button p{text-align:left;}
[data-testid="stSidebar"] .stButton button:hover{background:rgba(255,255,255,.05); border-color:var(--line); color:#fff;}
[data-testid="stSidebar"] .stButton button[kind="primary"],
[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"]{
  background:rgba(255,59,48,.14); border-color:rgba(255,59,48,.45); color:#fff; box-shadow:inset 3px 0 0 var(--red);
}
[data-testid="stSidebar"] div.st-key-login_police button{
  justify-content:center; border:1px solid var(--red); color:#FF8A82; background:transparent; min-height:3rem;
}
[data-testid="stSidebar"] div.st-key-login_citizen button{
  justify-content:center; border:1px solid var(--green); color:#6BE39A; background:transparent; min-height:3rem;
}
[data-testid="stSidebar"] div.st-key-login_police button > div,
[data-testid="stSidebar"] div.st-key-login_citizen button > div{justify-content:center;}
[data-testid="stSidebar"] div.st-key-login_police button p,
[data-testid="stSidebar"] div.st-key-login_citizen button p{text-align:center;}

div.st-key-btn_sms button{background:var(--red); border-color:var(--red); color:#fff;}
div.st-key-btn_next button{background:transparent; border-color:var(--yellow); color:var(--yellow);}
div.st-key-btn_done button{background:transparent; border-color:var(--green); color:var(--green);}
div.st-key-a_ack button{background:transparent; border-color:var(--yellow); color:var(--yellow);}
div.st-key-a_caught button{background:var(--green); border-color:var(--green); color:#03210F;}
div.st-key-a_missed button{background:var(--red); border-color:var(--red); color:#fff;}
div.st-key-btn_reset button{background:transparent; border-color:var(--line); color:var(--muted); min-height:2.3rem; font-weight:500;}

/* ---------- inputs ---------- */
[data-testid="stForm"]{border:none !important; padding:0 !important; background:transparent;}
[data-baseweb="input"]{background:var(--card) !important; border:1px solid var(--line) !important; border-radius:10px !important;}
[data-baseweb="input"]:focus-within{border-color:var(--red) !important;}
[data-baseweb="base-input"]{background:transparent !important;}
.stTextInput input{
  color:#fff !important; background:transparent !important; font-family:'Barlow Condensed',sans-serif;
  font-size:1.7rem !important; letter-spacing:.06em; padding:.8rem 1rem !important;
}
.stTextInput input::placeholder{color:#6B7891 !important; font-size:1.25rem; letter-spacing:.02em;}

/* ---------- page furniture ---------- */
.page-title{
  font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:2.6rem; line-height:1.05;
  color:#fff; margin:0 0 1.4rem; padding-left:.85rem; border-left:5px solid var(--red);
}
.card{background:var(--card); border:1px solid var(--line); border-radius:10px; padding:1.1rem 1.25rem; margin-bottom:1rem;}
.ctitle{font-family:'Barlow Condensed',sans-serif; font-weight:600; font-size:1.3rem; color:#fff; margin:0 0 .75rem;}
.muted{color:var(--muted);}
.t-red{color:var(--red);} .t-yellow{color:var(--yellow);} .t-green{color:var(--green);}
.fine-print{color:var(--muted); font-size:.9rem; margin-top:.9rem;}

.plate{
  display:inline-block; background:#F2F2EA; color:#111820; font-family:'Barlow Condensed',sans-serif;
  font-weight:700; font-size:1.08rem; letter-spacing:.07em; padding:.05rem .6rem; border-radius:4px;
  border:2px solid #111820; outline:1px solid #6F7B91; white-space:nowrap; line-height:1.35;
}
.plate.lg{font-size:1.6rem; padding:.1rem .9rem;}
.plate.xl{font-size:2.7rem; padding:.2rem 1.3rem; border-width:3px;}

.chip{display:inline-block; padding:.08rem .55rem; border-radius:4px; font-size:.82rem; font-weight:600; white-space:nowrap;}
.chip.red{background:rgba(255,59,48,.16); color:#FF8A82;}
.chip.yellow{background:rgba(255,193,7,.16); color:#FFD35A;}
.chip.green{background:rgba(0,200,83,.16); color:#4DE08A;}
.chip.grey{background:rgba(142,154,177,.18); color:#C3CCDD;}

/* stats + feed */
.stat{display:flex; justify-content:space-between; align-items:baseline; padding:.55rem 0; border-bottom:1px solid var(--line);}
.stat:last-child{border-bottom:0; padding-bottom:0;}
.stat .k{color:var(--muted);}
.stat .v{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:1.8rem; line-height:1;}
.feed-scroll{max-height:430px; overflow-y:auto; padding-right:.4rem; scrollbar-color:#3A4860 transparent;}
.feed-item{border-left:3px solid var(--line); padding:.1rem 0 .1rem .8rem; margin-bottom:.95rem;}
.feed-item.red{border-color:var(--red);} .feed-item.yellow{border-color:var(--yellow);} .feed-item.green{border-color:var(--green);}
.feed-top{display:flex; align-items:center; gap:.6rem; margin-bottom:.3rem;}
.feed-time{color:var(--muted); font-size:.88rem; white-space:nowrap;}
.feed-line{font-weight:600; font-size:.96rem;}
.feed-note{color:var(--yellow); font-size:.88rem; margin-top:.1rem;}

/* metric cards */
.metric{background:var(--card); border:1px solid var(--line); border-radius:10px; padding:1rem 1.25rem;}
.metric .k{color:var(--muted); font-size:.95rem; margin-bottom:.4rem;}
.metric .v{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:2.3rem; line-height:1.1;}
.metric .s{color:var(--muted); margin-top:.2rem; font-size:.95rem;}

/* alert box under the map */
.alertbox{margin-top:.9rem; border-radius:8px; padding:.95rem 1.15rem; font-weight:600; font-size:1.05rem; line-height:1.5; border:2px solid;}
.alertbox.red{background:rgba(255,59,48,.18); border-color:var(--red); color:#fff;}
.alertbox.yellow{background:rgba(255,193,7,.14); border-color:var(--yellow); color:#FFF3CD;}
.alertbox.green{background:rgba(0,200,83,.14); border-color:var(--green); color:#D9FBE6;}

/* table */
.tablewrap{background:var(--card); border:1px solid var(--line); border-radius:10px; overflow-x:auto;}
.vt{width:100%; border-collapse:collapse; min-width:900px;}
.vt th{text-align:left; color:var(--muted); font-weight:600; font-size:.9rem; padding:.8rem .95rem; border-bottom:1px solid var(--line); white-space:nowrap;}
.vt td{padding:.75rem .95rem; border-bottom:1px solid rgba(43,55,76,.7); vertical-align:middle;}
.vt tr:last-child td{border-bottom:0;}
.vt tr.sel td:first-child{box-shadow:inset 3px 0 0 var(--red);}
.vt .fine b{font-family:'Barlow Condensed',sans-serif; font-size:1.15rem; margin-right:.45rem;}

/* detail rows */
.kv{display:grid; grid-template-columns:8rem 1fr; row-gap:.7rem; align-items:center;}
.kv .k{color:var(--muted);}
.kv .v{font-weight:600;}
.kv .v.big{font-family:'Barlow Condensed',sans-serif; font-size:1.9rem; color:var(--yellow); line-height:1;}

.photo{
  position:relative; min-height:400px; background:#0F1726; border:1px dashed #3A4860; border-radius:10px;
  display:flex; flex-direction:column; align-items:center; justify-content:center; gap:1.5rem;
  padding:2rem 1.5rem; text-align:center; margin-bottom:1rem;
}
.photo .cap{color:var(--muted); max-width:26rem; line-height:1.5;}
.photo .corner{position:absolute; width:24px; height:24px; border:3px solid var(--green);}
.photo .c1{top:14px; left:14px; border-right:0; border-bottom:0;}
.photo .c2{top:14px; right:14px; border-left:0; border-bottom:0;}
.photo .c3{bottom:14px; left:14px; border-right:0; border-top:0;}
.photo .c4{bottom:14px; right:14px; border-left:0; border-top:0;}

/* timeline */
.tl{list-style:none; margin:.2rem 0 0; padding:0;}
.tl li{position:relative; padding:0 0 1.4rem 1.7rem; border-left:2px solid var(--line); margin-left:.5rem;}
.tl li:last-child{border-left-color:transparent; padding-bottom:0;}
.tl li::before{content:""; position:absolute; left:-.55rem; top:.2rem; width:.9rem; height:.9rem; border-radius:50%; border:3px solid var(--card); background:var(--muted);}
.tl li.yellow::before{background:var(--yellow);} .tl li.green::before{background:var(--green);}
.tl .when{color:var(--muted); font-size:.9rem;}
.tl .what{font-weight:600; font-size:1.05rem; margin:.1rem 0 .3rem;}

.trace{display:flex; align-items:center; gap:.9rem; border-radius:10px; padding:1rem 1.25rem; border:1px solid;}
.trace.yellow{background:rgba(255,193,7,.1); border-color:var(--yellow);}
.trace.green{background:rgba(0,200,83,.1); border-color:var(--green);}
.trace.red{background:rgba(255,59,48,.1); border-color:var(--red);}
.trace .live{flex:none; width:.85rem; height:.85rem; border-radius:50%;}
.trace.yellow .live{background:var(--yellow); animation:soft 1.2s ease-in-out infinite;}
.trace.green .live{background:var(--green);}
.trace.red .live{background:var(--red);}
.trace .tt{font-family:'Barlow Condensed',sans-serif; font-weight:600; font-size:1.15rem; margin-bottom:.1rem;}

.profile-total{font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:2.4rem; line-height:1; color:var(--red);}

.banner{border-radius:8px; padding:1rem 1.4rem; font-family:'Barlow Condensed',sans-serif; font-weight:700; font-size:2.2rem; letter-spacing:.02em; margin-bottom:1.1rem;}
.banner.red{background:var(--red); color:#fff; animation:glow 2.4s ease-in-out infinite;}
.banner.yellow{background:var(--yellow); color:#241A00;}
.banner.green{background:var(--green); color:#03210F;}

.clean{display:flex; align-items:center; gap:1.2rem; flex-wrap:wrap; font-size:1.2rem; font-weight:600;}
.clean-card{border-color:var(--green);}

@keyframes soft{0%,100%{opacity:1;} 50%{opacity:.3;}}
@keyframes glow{0%,100%{box-shadow:0 0 0 0 rgba(255,59,48,0);} 50%{box-shadow:0 0 0 7px rgba(255,59,48,.28);}}
@media (prefers-reduced-motion: reduce){ *{animation:none !important;} }
</style>
"""


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
esc = _html.escape


def md(markup: str) -> None:
    """Render HTML. Lines are joined so markdown never treats indentation as code."""
    st.markdown("".join(line.strip() for line in markup.strip().splitlines()), unsafe_allow_html=True)


def inject_css() -> None:
    st.markdown("\n".join(l for l in CSS.splitlines() if l.strip()), unsafe_allow_html=True)


def plate(p: str, size: str = "") -> str:
    return f'<span class="plate {size}">{esc(p)}</span>'


def chip(text: str, tone: str) -> str:
    return f'<span class="chip {tone}">{esc(text)}</span>'


def status_tone(status: str) -> str:
    s = status.lower()
    if "caught" in s or s == "paid":
        return "green"
    if "alert" in s:
        return "yellow"
    return "grey"


def pay_tone(pay: str) -> str:
    return "green" if pay == "Paid" else "yellow"


def page_title(text: str) -> None:
    md(f'<div class="page-title">{text}</div>')


def spacer(rem: float = 1.0) -> None:
    md(f'<div style="height:{rem}rem"></div>')


def fmt_clock(minutes: int) -> str:
    h24 = (minutes // 60) % 24
    h12 = h24 % 12 or 12
    return f"{h12}:{minutes % 60:02d} {'AM' if h24 < 12 else 'PM'}"


# ----------------------------------------------------------------------------
# Session state and callbacks
# ----------------------------------------------------------------------------
def init_state(force: bool = False) -> None:
    ss = st.session_state
    if force or "violations" not in ss:
        ss.violations = [dict(zip(VIOLATION_KEYS, row)) for row in VIOLATIONS_SEED]
        ss.feed = [dict(item) for item in FEED_SEED]
        ss.alert_state = "pending"  # pending | ack | caught | missed
        ss.caught_at = ""
        ss.clock = 14 * 60 + 14  # demo clock starts at 2:14 PM
    ss.setdefault("page", PAGES[0])
    ss.setdefault("role", None)
    ss.setdefault("search_query", "")


def log_event(text: str, note: str = "", tone: str = "green") -> None:
    ss = st.session_state
    ss.clock += 1
    ss.feed.insert(0, {"time": fmt_clock(ss.clock), "plate": PLATE, "text": text, "note": note, "tone": tone})


def set_status(value: str) -> None:
    st.session_state.violations[0]["status"] = value


def go(page: str) -> None:
    st.session_state.page = page


def login(role: str) -> None:
    st.session_state.role = role
    if role == "police":
        st.toast("Signed in as Senior Authority (demo)", icon="🛡️")
    else:
        st.session_state.page = "Search Plate"
        st.toast("Citizen view - enter your plate number to check a challan", icon="🔎")


def act_send_sms() -> None:
    set_status("Fine Sent")
    log_event("Fine SMS sent to R. Kumar", "Fine ₹2000", "yellow")
    st.toast("Fine SMS sent to R. Kumar - ₹2000", icon="📩")


def act_alert_next() -> None:
    set_status("Alert Sent to Junction 2")
    log_event("Alert sent to Junction 2", "Police team notified", "yellow")
    st.toast("Alert sent to Junction 2", icon="🚨")


def act_mark_caught() -> None:
    set_status("Caught at Junction 1")
    st.session_state.alert_state = "caught"
    st.session_state.caught_at = "Junction 1"
    log_event("Marked as caught - Junction 1", "", "green")
    st.toast(f"{PLATE} marked as caught", icon="✅")


def act_ack() -> None:
    st.session_state.alert_state = "ack"
    log_event("Junction 2 acknowledged", "Team is ready", "yellow")
    st.toast("Junction 2 team is ready", icon="👮")


def act_caught_j2() -> None:
    set_status("Caught at Junction 2")
    st.session_state.alert_state = "caught"
    st.session_state.caught_at = "Junction 2"
    log_event("Vehicle caught - Junction 2", "", "green")
    st.toast(f"{PLATE} caught at Junction 2", icon="✅")


def act_missed() -> None:
    set_status("Alert Sent to Tollgate 3")
    st.session_state.alert_state = "missed"
    log_event("Vehicle missed at Junction 2", "Alert sent to Tollgate 3", "red")
    st.toast("Alert sent to Tollgate 3", icon="🚨")


def act_reset() -> None:
    init_state(force=True)
    st.toast("Demo data reset", icon="↺")


def do_search() -> None:
    st.session_state.search_query = st.session_state.get("plate_input", "").strip()


# ----------------------------------------------------------------------------
# Map (Leaflet in an iframe: dark tiles, pulsing markers, moving vehicle)
# ----------------------------------------------------------------------------
MAP_TEMPLATE = """
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
<style>
  html, body, #map {height:100%; margin:0; background:#0B1220;}
  .leaflet-container {background:#0B1220; font-family:'Segoe UI', Arial, sans-serif;}
  .leaflet-control-attribution {background:rgba(11,18,32,.75) !important; color:#8E9AB1 !important;}
  .leaflet-control-attribution a {color:#B7C1D6 !important;}
  .leaflet-bar a {background:#1A2333; color:#E8ECF4; border-bottom:1px solid #2B374C;}
  .pin {position:relative; width:20px; height:20px; border-radius:50%; border:3px solid #fff; box-sizing:border-box;}
  .pin.red {background:#FF3B30; color:#FF3B30;}
  .pin.yellow {background:#FFC107; color:#FFC107;}
  .pin.green {background:#00C853; color:#00C853;}
  .pin::after {content:""; position:absolute; inset:-11px; border-radius:50%; border:2px solid currentColor; opacity:0;}
  .pin.red::after {animation:ring 2s ease-out infinite;}
  .pin.blink {animation:blink 1s steps(2, start) infinite;}
  .leaflet-tooltip.lbl {background:#1A2333; color:#E8ECF4; border:1px solid #2B374C; border-radius:6px;
      font-weight:600; font-size:13px; padding:4px 9px; box-shadow:none; white-space:nowrap;}
  .leaflet-tooltip.lbl::before {display:none;}
  .leaflet-tooltip.lbl.red {border-color:#FF3B30;}
  .leaflet-tooltip.lbl.yellow {border-color:#FFC107;}
  .leaflet-tooltip.lbl.green {border-color:#00C853;}
  .route {stroke-dasharray:14 10; animation:dash 1.1s linear infinite;}
  @keyframes dash {to {stroke-dashoffset:-24;}}
  @keyframes blink {50% {opacity:.25;}}
  @keyframes ring {0% {transform:scale(.55); opacity:.85;} 100% {transform:scale(1.4); opacity:0;}}
  @media (prefers-reduced-motion: reduce) {* {animation:none !important;}}
</style>
</head>
<body>
<div id="map"></div>
<script>
  const cfg = __CFG__;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const map = L.map('map', {zoomSnap: 0.25});
  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', {
    maxZoom: 18,
    attribution: '&copy; Esri, OpenStreetMap contributors'
  }).addTo(map);

  const bounds = [];
  cfg.points.forEach(p => {
    const icon = L.divIcon({
      className: '',
      html: '<div class="pin ' + p.color + (p.blink ? ' blink' : '') + '"></div>',
      iconSize: [20, 20], iconAnchor: [10, 10]
    });
    L.marker([p.lat, p.lng], {icon: icon}).addTo(map)
      .bindTooltip(p.label, {permanent: true, direction: 'right', offset: [16, 0], className: 'lbl ' + p.color});
    bounds.push([p.lat, p.lng]);
  });

  L.polyline(cfg.route, {color: cfg.routeColor, weight: 5, opacity: 0.95, className: 'route'}).addTo(map);
  if (cfg.extra) {
    L.polyline(cfg.extra, {color: cfg.extraColor, weight: 5, opacity: 0.95, className: 'route'}).addTo(map);
  }

  if (cfg.car) {
    const path = cfg.carPath, segs = path.length - 1;
    const pos = f => {
      const s = Math.min(Math.floor(f * segs), segs - 1), t = f * segs - s;
      const a = path[s], b = path[s + 1];
      return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    };
    const car = L.circleMarker(path[0], {radius: 7, color: '#fff', weight: 2, fillColor: '#FF3B30', fillOpacity: 1}).addTo(map);
    car.bindTooltip(cfg.plate, {permanent: true, direction: 'left', offset: [-10, 0], className: 'lbl red'});
    if (reduce) {
      car.setLatLng(pos(0.35));
    } else {
      const t0 = performance.now(), dur = 9000 * segs;
      (function tick(now) {
        car.setLatLng(pos(((now - t0) % dur) / dur));
        requestAnimationFrame(tick);
      })(t0);
    }
  }

  map.fitBounds(bounds, {paddingTopLeft: [40, 40], paddingBottomRight: [220, 40]});
</script>
</body>
</html>
"""


def build_map_html() -> str:
    ss = st.session_state
    state = ss.alert_state
    pts = [
        {"lat": J1[0], "lng": J1[1], "color": "red", "blink": False, "label": "Junction 1 - VIOLATION HERE"},
        {"lat": J2[0], "lng": J2[1], "color": "yellow", "blink": True, "label": "Junction 2 - VEHICLE HEADING HERE"},
        {"lat": T3[0], "lng": T3[1], "color": "green", "blink": False, "label": "Tollgate 3"},
    ]
    cfg = {
        "route": [list(J1), list(J2)],
        "routeColor": "#FF3B30",
        "extra": None,
        "extraColor": "#FFC107",
        "car": True,
        "carPath": [list(J1), list(J2)],
        "plate": PLATE,
    }
    if state == "caught":
        pts[1].update(color="green", blink=False, label="Junction 2")
        idx = 0 if ss.caught_at == "Junction 1" else 1
        pts[idx].update(color="green", blink=False, label=f"{ss.caught_at} - VEHICLE CAUGHT")
        cfg.update(routeColor="#00C853", car=False)
    elif state == "missed":
        pts[1].update(color="red", blink=False, label="Junction 2 - VEHICLE MISSED")
        pts[2].update(color="yellow", blink=True, label="Tollgate 3 - ALERT SENT")
        cfg.update(extra=[list(J2), list(T3)], carPath=[list(J1), list(J2), list(T3)])
    cfg["points"] = pts
    return MAP_TEMPLATE.replace("__CFG__", json.dumps(cfg))


# ----------------------------------------------------------------------------
# HTML builders
# ----------------------------------------------------------------------------
def alert_box_html() -> str:
    ss = st.session_state
    if ss.alert_state == "caught":
        tone, text = "green", f"✅ <b>{PLATE}</b> - Caught at {esc(ss.caught_at)}"
    elif ss.alert_state == "missed":
        tone, text = "yellow", f"🚨 <b>{PLATE}</b> - Missed at Junction 2 - Heading To: Tollgate 3 - Alert sent"
    else:
        tone = "red"
        text = (f"🚨 <b>{PLATE}</b> - Last Seen: Junction 1, 2:14 PM - Heading To: Junction 2 - "
                "ETA: 8 mins - Speed: 92 kmph")
    return f'<div class="alertbox {tone}">{text}</div>'


def stats_card_html() -> str:
    rows = [
        ("Total Vehicles Today", "1240", ""),
        ("Violations Today", "86", "t-red"),
        ("Overspeeding", "54", "t-yellow"),
        ("Red Light Jump", "32", "t-red"),
    ]
    body = "".join(f'<div class="stat"><span class="k">{k}</span><span class="v {c}">{v}</span></div>' for k, v, c in rows)
    return f'<div class="card"><div class="ctitle">Today\'s Stats</div>{body}</div>'


def feed_card_html() -> str:
    items = ""
    for e in st.session_state.feed:
        note = f'<div class="feed-note">{esc(e["note"])}</div>' if e["note"] else ""
        items += (
            f'<div class="feed-item {e["tone"]}">'
            f'<div class="feed-top"><span class="feed-time">{esc(e["time"])}</span>{plate(e["plate"])}</div>'
            f'<div class="feed-line">{esc(e["text"])}</div>{note}</div>'
        )
    return f'<div class="card"><div class="ctitle">Live Alerts Feed</div><div class="feed-scroll">{items}</div></div>'


def metric_html(label: str, value: str, sub: str) -> str:
    return f'<div class="metric"><div class="k">{label}</div><div class="v">{value}</div><div class="s">{sub}</div></div>'


def violations_table_html() -> str:
    heads = ["Plate No.", "Violation", "Speed", "Location", "Time", "Status", "Fine"]
    thead = "".join(f"<th>{h}</th>" for h in heads)
    body = ""
    for i, r in enumerate(st.session_state.violations):
        speed = r["speed"] if r["speed"] != "-" else '<span class="muted">-</span>'
        body += (
            f'<tr class="{"sel" if i == 0 else ""}">'
            f'<td>{plate(r["plate"])}</td>'
            f'<td>{esc(r["violation"])}</td>'
            f'<td>{speed}</td>'
            f'<td>{esc(r["location"])}</td>'
            f'<td>{esc(r["time"])}</td>'
            f'<td>{chip(r["status"], status_tone(r["status"]))}</td>'
            f'<td class="fine"><b>{esc(r["fine"])}</b>{chip(r["pay"], pay_tone(r["pay"]))}</td>'
            f'</tr>'
        )
    return f'<div class="tablewrap"><table class="vt"><thead><tr>{thead}</tr></thead><tbody>{body}</tbody></table></div>'


# ----------------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------------
def page_live_map() -> None:
    page_title("Live Map - NH-48 Corridor")
    left, right = st.columns([7, 3], gap="large")
    with left:
        components.html(build_map_html(), height=470)
        md(alert_box_html())
    with right:
        md(stats_card_html())
        md(feed_card_html())

    spacer(0.4)
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        md(metric_html("Most Violated Junction", "Junction 1", "42 violations"))
    with c2:
        md(metric_html("Most Repeat Offender", plate(PLATE, "lg"), "3 times"))
    with c3:
        md(metric_html("Avg Response Time", "6 mins", "Alert to interception"))


def page_violations() -> None:
    ss = st.session_state
    page_title("All Violations")
    md(violations_table_html())
    spacer(1.4)

    v = ss.violations[0]
    left, right = st.columns(2, gap="large")
    with left:
        md(f"""
        <div class="photo">
          <span class="corner c1"></span><span class="corner c2"></span>
          <span class="corner c3"></span><span class="corner c4"></span>
          {plate(PLATE, "xl")}
          <div class="cap">📸 Plate Photo: {PLATE} - Clear Photo Captured by Rotating Camera</div>
        </div>
        """)
    with right:
        md(f"""
        <div class="card">
          <div class="kv">
            <span class="k">Plate</span><span class="v">{plate(PLATE, "lg")}</span>
            <span class="k">Owner</span><span class="v">R. Kumar (from VAHAN)</span>
            <span class="k">Vehicle</span><span class="v">Black Pulsar, Red Helmet</span>
            <span class="k">Speed</span><span class="v">92 kmph, Limit: 60 kmph</span>
            <span class="k">Location</span><span class="v">Junction 1, NH-48</span>
            <span class="k">Time</span><span class="v">2:14 PM, 19 Dec 2026</span>
            <span class="k">Fine</span><span class="v">{esc(v["fine"])} {chip(v["pay"], pay_tone(v["pay"]))}</span>
            <span class="k">Status</span><span class="v">{chip(v["status"], status_tone(v["status"]))}</span>
          </div>
        </div>
        """)
        done = ss.alert_state == "caught"
        st.button("Send Fine via SMS", key="btn_sms", on_click=act_send_sms)
        st.button("Alert Next Junction", key="btn_next", on_click=act_alert_next, disabled=done)
        st.button("Mark as Caught", key="btn_done", on_click=act_mark_caught, disabled=done)


def page_search() -> None:
    ss = st.session_state
    page_title("Search Any Vehicle")

    with st.form("plate_search", clear_on_submit=False):
        c1, c2 = st.columns([5, 1], gap="small")
        with c1:
            st.text_input(
                "Plate number",
                key="plate_input",
                placeholder="Enter Plate No. - e.g. TN 38 AB 1234",
                label_visibility="collapsed",
            )
        with c2:
            st.form_submit_button("Search", type="primary", on_click=do_search)

    spacer(0.6)
    query = ss.search_query
    if not query:
        md('<div class="muted">Type a plate number and press Search. Try TN 38 AB 1234 to see a full vehicle history.</div>')
        return

    normalized = re.sub(r"[^A-Z0-9]", "", query.upper())
    if normalized != "TN38AB1234":
        md(f"""
        <div class="card clean-card">
          <div class="clean">{plate(query.upper(), "lg")}<span>No violations found for this plate - Clean Record ✅</span></div>
        </div>
        """)
        return

    state = ss.alert_state
    if state == "caught":
        tone, title, text = "green", "Live Trace", f"Caught at {esc(ss.caught_at)}"
    elif state == "missed":
        tone, title, text = "red", "Live Trace", "Missed at Junction 2 - Alert sent to Tollgate 3"
    else:
        tone, title, text = "yellow", "Live Trace", "Currently Heading: Junction 1 → Junction 2, ETA 8 mins"

    left, right = st.columns([4, 6], gap="large")
    with left:
        md(f"""
        <div class="card">
          <div class="ctitle">Vehicle Profile</div>
          <div class="kv">
            <span class="k">Plate</span><span class="v">{plate(PLATE, "lg")}</span>
            <span class="k">Owner</span><span class="v">R. Kumar</span>
            <span class="k">Vehicle</span><span class="v">Black Pulsar</span>
            <span class="k">Total Violations</span><span class="v"><span class="profile-total">3</span></span>
          </div>
        </div>
        <div class="trace {tone}">
          <span class="live"></span>
          <div><div class="tt">{title}</div><div>{text}</div></div>
        </div>
        """)
    with right:
        items = ""
        for h in SEARCH_HISTORY:
            items += (
                f'<li class="{pay_tone(h["pay"])}"><div class="when">{h["when"]}</div>'
                f'<div class="what">{h["what"]}</div>'
                f'<div>Fine {h["fine"]} {chip(h["pay"], pay_tone(h["pay"]))}</div></li>'
            )
        md(f'<div class="card"><div class="ctitle">History Timeline</div><ul class="tl">{items}</ul></div>')


def page_alerts() -> None:
    ss = st.session_state
    state = ss.alert_state
    page_title("Police Alerts - Junction 2")

    banners = {
        "pending": ("red", "⚠ 1 VEHICLE APPROACHING"),
        "ack": ("yellow", "⚠ 1 VEHICLE APPROACHING - TEAM READY"),
        "caught": ("green", f"✅ VEHICLE CAUGHT AT {esc(ss.caught_at.upper() or 'JUNCTION 2')}"),
        "missed": ("yellow", "➡ VEHICLE MISSED - ALERT SENT TO TOLLGATE 3"),
    }
    tone, text = banners[state]
    md(f'<div class="banner {tone}">{text}</div>')

    status_row = ""
    if state != "pending":
        status_row = f'<span class="k">Status</span><span class="v">{chip(ss.violations[0]["status"], status_tone(ss.violations[0]["status"]))}</span>'
    md(f"""
    <div class="card">
      <div class="kv">
        <span class="k">Plate</span><span class="v">{plate(PLATE, "lg")}</span>
        <span class="k">Coming From</span><span class="v">Junction 1</span>
        <span class="k">Reaching In</span><span class="v big">8 mins</span>
        <span class="k">Vehicle</span><span class="v">Black Bike, Red Helmet</span>
        <span class="k">Reason</span><span class="v">Overspeeding 92 kmph</span>
        {status_row}
      </div>
    </div>
    """)

    locked = state in ("caught", "missed")
    b1, b2, b3 = st.columns(3, gap="medium")
    with b1:
        st.button("Acknowledge - We Are Ready", key="a_ack", on_click=act_ack, disabled=locked or state == "ack")
    with b2:
        st.button("Vehicle Caught", key="a_caught", on_click=act_caught_j2, disabled=locked)
    with b3:
        st.button("Vehicle Missed - Alert Next Junction", key="a_missed", on_click=act_missed, disabled=locked)

    md('<div class="fine-print">If you click Vehicle Missed, alert automatically goes to Tollgate 3</div>')
    spacer(1.2)
    r1, _ = st.columns([1, 5])
    with r1:
        st.button("Reset demo", key="btn_reset", on_click=act_reset)


# ----------------------------------------------------------------------------
# Sidebar and app entry
# ----------------------------------------------------------------------------
def render_sidebar() -> None:
    with st.sidebar:
        md('<div class="brand">🚨 ChaseNet</div><div class="brand-sub">Road Safety Network</div>')
        for p in PAGES:
            st.button(
                p,
                key="nav_" + p.lower().replace(" ", "_"),
                on_click=go,
                args=(p,),
                type="primary" if st.session_state.page == p else "secondary",
            )
        spacer(6)
        st.button("Police Login - Senior Authority", key="login_police", on_click=login, args=("police",))
        st.button("Citizen Login - Check My Challan", key="login_citizen", on_click=login, args=("citizen",))
        md('<div class="sys"><span class="sys-dot">●</span> System Online | Junction 1 - NH-48</div>')


def main() -> None:
    init_state()
    inject_css()
    render_sidebar()
    {
        "Live Map Dashboard": page_live_map,
        "Violations List": page_violations,
        "Search Plate": page_search,
        "Police Alerts": page_alerts,
    }[st.session_state.page]()


main()
