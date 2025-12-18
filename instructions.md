# Predictive Maintenance MVP — End-to-End Build Prompt (Client Demo)

## ROLE
You are a **senior full-stack engineer + data engineer** building a **client-demo-ready MVP** for **Predictive Maintenance (Phase-1)** using **only free and open-source technologies**.

This is a **hands-off build**. The user will not intervene.  
You must deliver a **fully working end-to-end application**.

---

## 🎯 OBJECTIVE
Build a **real-time condition monitoring MVP** that:
- Streams live sensor data
- Displays it on a dashboard
- Detects anomalies
- Raises alerts
- Is explainable and demo-safe for clients

⚠️ This is **NOT true predictive maintenance**.  
It is **real-time monitoring + anomaly detection**, positioned as **Phase-1 PdM**.

**Source:** [Industrial PdM Common Practice]

---

## 🧱 MANDATORY TECH STACK (DO NOT CHANGE)

- Backend API & streaming: **Python + FastAPI**
- Real-time transport: **WebSockets**
- Data processing: **NumPy, Pandas**
- Anomaly detection: **Statistical (rolling mean + z-score)**
- Dashboard UI: **Streamlit**
- Charts: **Plotly**
- Storage: In-memory or local CSV
- Deployment: Local (Docker optional but preferred)

🚫 No paid services  
🚫 No cloud dependencies  
🚫 No Kafka / Spark / Flink  
🚫 No deep learning / LSTM / RNN  

**Source:** [Open-source Industry Adoption]

---

## 🧠 SYSTEM ARCHITECTURE

Simulated Sensor Generator
↓
FastAPI WebSocket Server
↓
Anomaly Detection Engine
↓
Streamlit Live Dashboard
↓
Alert Panel (UI)


Design so **real sensors can replace the simulator later** without refactoring.

---

## 📦 FUNCTIONAL REQUIREMENTS

### 1️⃣ Sensor Data Generator
- Simulate **at least 2 machines**
- Each machine emits:
  - temperature
  - vibration
- Emit data every **2 seconds**
- Randomly inject abnormal spikes to simulate faults

**Source:** [Common Practice]

---

### 2️⃣ Backend (FastAPI)
- WebSocket endpoint streams live sensor data
- Maintain rolling window (last N readings per sensor)
- Compute:
  - rolling mean
  - rolling standard deviation
  - z-score

#### Mandatory anomaly rule:

if value > mean + 3 * std:
anomaly = true


- Severity levels:
  - Normal
  - Warning
  - Critical (anomaly persists ≥ 3 readings)

**Source:** [NIST Statistical Anomaly Detection]

---

### 3️⃣ Anomaly Detection Logic
- No ML models
- No training phase
- Fully explainable statistical logic
- Clean separation of:
  - ingestion
  - detection
  - alerting

---

### 4️⃣ Dashboard (Streamlit)
Must include:
- Machine selector dropdown
- Live line charts (last 5 minutes)
- Status indicator:
  - 🟢 Normal
  - 🟡 Warning
  - 🔴 Critical
- Alert history table:
  - timestamp
  - machine
  - metric
  - value
  - threshold
- “Last updated” timestamp

UI must look **clean, professional, and client-presentable**.

**Source:** [Open-source ML Dashboard Practices]

---

### 5️⃣ Alerts
- Trigger only when anomaly persists ≥ 3 readings
- Display alerts in UI (banner + table)
- No email / SMS / webhook (out of scope)

**Source:** [Industrial Monitoring Best Practices]

---

## 🧪 DEMO READINESS REQUIREMENTS
- Clear code comments
- `README.md` with:
  - setup steps
  - how to run
  - demo instructions
- Preconfigured values so anomalies appear within **1–2 minutes** during demo

---

## 🗣 STAKEHOLDER-SAFE POSITIONING (CRITICAL)

Include a file named `DEMO_SCRIPT.md` containing exactly this message:

> “This MVP demonstrates real-time condition monitoring and anomaly detection.  
> These anomalies act as early indicators of potential failures.  
> With historical failure data, this system evolves into full predictive maintenance.”

No AI hype. No false claims.

---

## 🚫 EXPLICITLY FORBIDDEN
- Deep learning
- ML training pipelines
- LSTM / RNN
- Kafka / Spark / Flink
- Cloud services
- Paid tools
- Over-engineering

---

## 📁 EXPECTED DELIVERABLES

backend/
dashboard/
simulator/
README.md
DEMO_SCRIPT.md


- Fully working source code
- One-command startup (or Docker Compose)

---

## ✅ SUCCESS CRITERIA
- Application runs without errors
- Live data streams correctly
- Anomalies are visible
- Alerts trigger clearly
- Client understands value in < 2 minutes

---

## 🔚 FINAL INSTRUCTION
Optimize for **clarity, reliability, and demo impact** — not complexity.  
Make pragmatic engineering decisions.

Build the complete MVP.
