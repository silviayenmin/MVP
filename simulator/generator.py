import time
import random
import requests
import datetime
import sys

# Configuration
API_URL = "http://localhost:8000/ingest"
MACHINES = ["Loco-2045-Axle1", "Loco-2045-Axle2", "Loco-2045-Axle3"]
INTERVAL = 2.0 

def main():
    print(f"Starting Railway Sensor Simulator for {MACHINES}...")
    
    # State tracking
    fault_state = {m: 0 for m in MACHINES}
    
    while True:
        timestamp = datetime.datetime.now().isoformat()
        
        for machine in MACHINES:
            # Base values for Railway Axle
            # Normal bearing temp ~50-70C
            # Normal vib ~0.5g
            base_temp = 60.0
            base_vib = 0.5
            
            # Fault Logic
            if fault_state[machine] > 0:
                fault_state[machine] -= 1
                # Persistent Fault
                temp = base_temp + random.uniform(40, 60) # Overheating > 100C
                vib = base_vib + random.uniform(1.0, 2.0) # High vibration
                is_fault = True
            else:
                # Normal
                temp = base_temp + random.uniform(-5, 5)
                vib = base_vib + random.uniform(-0.1, 0.1)
                is_fault = False
                
                # 5% chance to start fault
                if random.random() < 0.05:
                    fault_duration = random.randint(5, 10)
                    fault_state[machine] = fault_duration
                    print(f"⚠️ FAULT STARTING for {machine}")

            data = {
                "machine_id": machine,
                "timestamp": timestamp,
                "bearing_temp": temp,
                "vibration_g": vib
            }
            
            try:
                requests.post(API_URL, json=data)
                if is_fault:
                    print(f"{machine} [FAULT] T={temp:.1f}C, V={vib:.2f}g")
                else:
                    print(f"{machine} T={temp:.1f}C, V={vib:.2f}g")
            except:
                pass
        
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
