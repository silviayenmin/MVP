import numpy as np
from collections import deque
from backend.models import SensorReading, AnomalyResult
# Note: We do DB log in main.py usually to keep detection pure, 
# but main.py needs to know about hard limits.
# We will implement Hard Limits in logic here.

class AnomalyDetector:
    def __init__(self, window_size=30):
        self.window_size = window_size
        self.history = {}
        self.anomaly_persistence = {}
        
        # Hard Limits
        self.TEMP_LIMIT = 90.0 # C
        self.VIB_LIMIT = 2.0 # g

    def process(self, reading: SensorReading) -> list[AnomalyResult]:
        machine_id = reading.machine_id
        results = []

        metrics = {
            'bearing_temp': reading.bearing_temp,
            'vibration_g': reading.vibration_g
        }

        if machine_id not in self.history:
            self.history[machine_id] = {k: deque(maxlen=self.window_size) for k in metrics.keys()}
            self.anomaly_persistence[machine_id] = {k: 0 for k in metrics.keys()}

        for metric, value in metrics.items():
            history = self.history[machine_id][metric]
            
            # --- 1. Statistical Check ---
            if len(history) < 5:
                mean = 0.0
                std = 0.0
                z_score = 0.0
            else:
                mean = np.mean(history)
                std = np.std(history)
                if std == 0:
                     z_score = 0.0
                else:
                     z_score = (value - mean) / std

            stat_anomaly = False
            if len(history) >= 5 and value > mean + (3 * std):
                stat_anomaly = True
            
            # --- 2. Hard Limit Check ---
            hard_anomaly = False
            limit_msg = ""
            if metric == 'bearing_temp' and value > self.TEMP_LIMIT:
                hard_anomaly = True
                limit_msg = f" > {self.TEMP_LIMIT}C"
            if metric == 'vibration_g' and value > self.VIB_LIMIT:
                hard_anomaly = True
                limit_msg = f" > {self.VIB_LIMIT}g"
            
            is_anomaly = stat_anomaly or hard_anomaly
            
            # Severity Logic
            severity = "Normal"
            if is_anomaly:
                self.anomaly_persistence[machine_id][metric] += 1
                
                # Immediate Critical if Hard Limit breached
                if hard_anomaly:
                     severity = "Critical"
                # Or if statistical anomaly persists
                elif self.anomaly_persistence[machine_id][metric] >= 3:
                     severity = "Critical"
                else:
                     severity = "Warning"
            else:
                self.anomaly_persistence[machine_id][metric] = 0

            # Update history
            history.append(value)

            results.append(AnomalyResult(
                machine_id=machine_id,
                timestamp=reading.timestamp,
                metric=metric,
                value=value,
                mean=float(mean),
                std=float(std),
                z_score=float(z_score),
                is_anomaly=is_anomaly,
                severity=severity
            ))

        return results
