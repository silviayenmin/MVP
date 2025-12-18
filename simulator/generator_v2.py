import time
import random
import requests
import datetime
import sys

# Configuration
API_URL = "http://localhost:8000/ingest"
MACHINES = ["Machine-Critical-Demo"]
INTERVAL = 2.0 

def main():
    print(f"Starting Forced Fault Simulator for {MACHINES}...")
    
    # State
    fault_active = False
    fault_counter = 0
    
    while True:
        base_temp = 60.0
        base_vib = 100.0
        
        # Logic: 
        # Normal for 10 readings.
        # Then Fault for 5 readings (Trigger Critical).
        # Then Normal.
        
        timestamp = datetime.datetime.now().isoformat()
        
        # Random toggle for demo purposes
        # Or just deterministic: 30s normal, 10s fault.
        cycle = int(time.time()) % 40
        
        temp = base_temp
        
        if cycle > 30: # Last 10 seconds of 40s cycle -> Fault
             temp = base_temp + 30.0 # Persistent spike
             print(f"⚠️ FAULT ACTIVE: {temp}")
        else:
             temp = base_temp + random.uniform(-1, 1)
             
        data = {
            "machine_id": "Machine-Critical-Demo",
            "timestamp": timestamp,
            "bearing_temp": temp,
            "vibration_g": base_vib + random.uniform(-2, 2)
        }

        try:
            requests.post(API_URL, json=data)
        except:
            pass
        
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
