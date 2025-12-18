from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class SensorReading(BaseModel):
    machine_id: str
    timestamp: datetime
    # Renaming to generic or specific railway terms
    # But for simplicity in logic, we'll map them:
    # temperature -> Axle Bearing Temp
    # vibration -> Bogie Vibration
    # We can keep field names same for code stability or change them. 
    # User said "proper design", so let's change them to be explicit.
    bearing_temp: float = Field(..., description="Axle Bearing Temperature (C)")
    vibration_g: float = Field(..., description="Vibration (g)")

class AnomalyResult(BaseModel):
    machine_id: str
    timestamp: datetime
    metric: str
    value: float
    mean: float
    std: float
    z_score: float
    is_anomaly: bool
    severity: str  # Normal, Warning, Critical

class Alert(BaseModel):
    timestamp: datetime
    machine_id: str
    message: str
    severity: str
    details: dict
