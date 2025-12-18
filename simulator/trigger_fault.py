import requests
import time
import datetime

API_URL = "http://localhost:8000/ingest"
MACHINE_ID = "Loco-2045-Axle1"

def trigger():
    print(f"Injecting CRITICAL AXLE FAULT on {MACHINE_ID}...")
    
    for i in range(5):
        data = {
            "machine_id": MACHINE_ID,
            "timestamp": datetime.datetime.now().isoformat(),
            "bearing_temp": 150.0, # Hotbox
            "vibration_g": 5.0 # Violent shaking
        }
        try:
            requests.post(API_URL, json=data)
            print(f"Sent Fault Packet {i+1}/5")
        except Exception as e:
            print(f"Failed: {e}")
        time.sleep(1)
    
    print("Fault complete.")

if __name__ == "__main__":
    trigger()
