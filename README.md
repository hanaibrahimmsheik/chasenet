# 🚨 ChaseNet - Road Safety Network

> **One Network. Every Life Counts.**
> ChaseNet connects **Citizens, Police, Hospitals & Mechanics** in one live network to cut road accident response time.

🔗 **Live Website:** https://chasenet-mhhfrjyahyihlwduzace9v.streamlit.app
🎥 **Demo Video:** https://drive.google.com/file/d/1tOQfvZf__kt7ODrZ3DN9S_4vNp_Vztb3/view?usp=sharing
📊 **Pitch Deck:** https://drive.google.com/file/d/1tveB6jzVJYYn3yWijesQYk44t1f2emqM/view?usp=sharing

> ⚠️ **Note:** This demo uses simulated data for alerts, locations and ETAs to demonstrate the full workflow.

---

## 💡 The Problem

- ~1.7 Lakh people die every year in India due to road accidents (MoRTH Road Accidents in India Report).
- Many deaths happen because help arrives late, and departments work separately with no single system.

## ✅ Our Solution - ChaseNet

### 📷 Core Idea: Rotating Cameras + Junction-to-Junction Alerts

This is what makes ChaseNet different:

- **Rotating Cameras** at junctions continuously scan for accidents, overspeeding and hit-and-run vehicles.
- When a camera detects an incident, it triggers an alert to the **next junction** instantly.
- **Junction-to-Junction Vehicle Alerts:** If a vehicle flees, the alert with vehicle number + direction is forwarded junction-by-junction, so police at the next junction can intercept it.
- This creates a live chase chain across the city, instead of one isolated CCTV feed.

**Demo scenario (NH-48 corridor, Coimbatore):**

1. Junction 1 camera captures `TN 38 AB 1234` overspeeding at 92 kmph.
2. Alert with plate, speed and direction goes to Junction 2 (ETA 8 mins).
3. Junction 2 police acknowledge and get ready.
4. Vehicle **caught** → case closed. Vehicle **missed** → alert is forwarded to Tollgate 3 automatically.

### 👥 Four Roles, One Platform

#### 👤 Citizen
- Report an accident quickly with photo + location
- Live tracking of Ambulance / Police / Mechanic
- SOS button for emergencies

#### 👮 Police Command Center
- Live dashboard of all active alerts on a map
- Acknowledge an alert in 1 tap
- Vehicle Caught / Missed with live status
- ETA calculated for the nearest patrol
- Audit log of every action taken

#### 🏥 Hospital Dashboard
- Live incoming casualty alerts
- Bed + ICU availability
- Accept / Prepare for patient in 1 tap

#### 🔧 Mechanic Network
- Live breakdown requests nearby
- Accept a job and navigate to the location

---

## 🛠️ Tech Stack

- **Frontend / App:** Streamlit, Python
- **Backend:** Python
- **Maps:** Leaflet map embedded in Streamlit
- **Data:** Simulated dummy data (no database in this demo)
- **Deployment:** Streamlit Community Cloud

## 🚀 How To Run

```bash
git clone https://github.com/hanaibrahimmsheik/chasenet.git
cd chasenet
pip install -r requirements.txt
streamlit run app.py
```

Then open `http://localhost:8501` in your browser.

## 📂 Project Structure

```
chasenet/
├── app.py              # Main ChaseNet app (all roles)
├── requirements.txt    # Dependencies
└── README.md           # This file
```

## 🗺️ Roadmap

- Real camera feeds with automatic number-plate recognition (ANPR)
- Live routing and ETA from a maps API
- Persistent database for alerts and violations
- Tamper-proof audit log (blockchain-backed)
- Reward points for verified citizen reports
- Blood bank availability for hospitals
- Mechanic pricing transparency and ratings
- Live crime map and CCTV management

## 🎯 Impact (Design Goals)

- Accident reporting in seconds instead of manual phone calls
- Automatic dispatch instead of manual coordination between departments
- One shared platform for all four stakeholders

*These are design goals for the prototype, not measured results.*

## 👥 Team RizzNet - Hana Ibrahim Sheik

---

2026 Team RizzNet | ChaseNet - Because every second saves a life.
