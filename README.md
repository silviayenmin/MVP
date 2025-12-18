# Predictive Maintenance MVP

**Client-Demo-Ready MVP Phase-1**

## 🧱 Mandatory Tech Stack
- **Backend**: Python + FastAPI
- **Transport**: WebSockets / HTTP
- **Processing**: NumPy, Pandas (Rolling Mean + Z-Score)
- **Dashboard**: Streamlit + Plotly
- **Simulator**: Python Script

## 🚀 Setup & Run

### 1. Prerequisites
- Python 3.9+ installed
- Git

### 2. Installation
```bash
pip install -r requirements.txt
```

### 3. Run the Application
You need 3 terminals (or use Docker if configured, but direct run is simplest).

**Terminal 1: Backend** 
```bash
uvicorn backend.main:app --reload
# Runs at http://localhost:8000
```

**Terminal 2: Simulator**
```bash
python simulator/generator.py
# Simulates data from Machine-01, Machine-02
```

**Terminal 3: Dashboard**
```bash
streamlit run dashboard/app.py
# Opens http://localhost:8501
```

## 🧪 Demo Instructions
1. **Start all 3 components** as above.
2. Open the **Streamlit Dashboard**.
3. Observe **Live Charts** showing Temperature and Vibration.
4. Wait approx **1-2 minutes**.
5. The Simulator will inject a **spike** (Temperature +20-40°C or Vibration +50-100Hz).
6. **Backend** detects `Value > Mean + 3*Std`.
7. **Dashboard** Status updates to **🟡 Warning** or **🔴 Critical**.
8. **Alert History** table logs the incident.

## 🧠 Anomaly Logic
- **Method**: Rolling Statistical Analysis (Z-Score)
- **Window**: Last 30 readings
- **Rule**: Anomaly if `Value > Mean + 3 * StdDev`
- **Critical Alert**: If anomaly persists for ≥ 3 consecutive readings.

---
**Note**: This is Phase-1. No ML models are used yet.
