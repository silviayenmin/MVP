from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict
from pydantic import BaseModel
from backend.models import SensorReading
from backend.anomaly import AnomalyDetector
from backend.db import init_db, log_alert, get_recent_alerts, add_user, get_user, verify_password

app = FastAPI(title="Railway Monitor API")

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

# Initialize DB
init_db()

detector = AnomalyDetector()
latest_readings: Dict[str, Dict] = {} 

# --- Auth Models ---
class UserAuth(BaseModel):
    username: str
    password: str
    role: str = "Viewer" # Default

class LoginAuth(BaseModel):
    username: str
    password: str

# --- Auth Endpoints ---
@app.post("/auth/signup")
async def signup(user: UserAuth):
    success = add_user(user.username, user.password, user.role)
    if not success:
        raise HTTPException(status_code=400, detail="Username already exists")
    return {"message": "User created successfully"}

@app.post("/auth/login")
async def login(user_auth: LoginAuth):
    user = get_user(user_auth.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(user_auth.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    return {"status": "success", "username": user['username'], "role": user['role']}

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    async def broadcast(self, message: dict):
        to_remove = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                to_remove.append(connection)
        for c in to_remove:
            if c in self.active_connections: self.active_connections.remove(c)

manager = ConnectionManager()

@app.get("/state")
async def get_state():
    # Fetch alerts from DB instead of memory
    alerts = get_recent_alerts(50)
    return {
        "latest_readings": latest_readings,
        "alerts": alerts
    }

@app.post("/ingest")
async def ingest_reading(reading: SensorReading):
    results = detector.process(reading)
    
    if reading.machine_id not in latest_readings:
        latest_readings[reading.machine_id] = {}
    
    latest_readings[reading.machine_id] = {
        'timestamp': reading.timestamp.isoformat(),
        'bearing_temp': reading.bearing_temp,
        'vibration_g': reading.vibration_g
    }

    # Store alerts
    for res in results:
        if res.severity in ["Critical", "Warning"]:
            alert_dict = {
                "timestamp": res.timestamp.isoformat(),
                "machine_id": res.machine_id,
                "metric": res.metric,
                "value": res.value,
                "severity": res.severity
            }
            # Log to SQLite
            log_alert(alert_dict)

    return {"status": "processed"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
