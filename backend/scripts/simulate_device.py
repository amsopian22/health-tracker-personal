import asyncio
import random
import time
from datetime import datetime, timedelta
import httpx

# Configuration
API_URL = "http://localhost:8000/api/v1/sensor/ingest"
DEVICE_ID = "redmi 14"
INTERVAL = 5  # Seconds between readings

async def generate_realistic_reading(last_reading=None):
    """
    Generates a realistic sensor reading based on the previous one.
    Simulates a person doing light activity.
    """
    now = datetime.utcnow()
    
    if last_reading:
        # Random walk for heart rate (smooth changes)
        hr_change = random.randint(-2, 3) # Slight bias upwards to simulate activity
        heart_rate = max(50, min(150, last_reading["heart_rate"] + hr_change))
        
        # Accumulate steps
        steps_increment = random.randint(0, 10) if heart_rate > 60 else 0
        steps = last_reading["steps"] + steps_increment
        
        # Calories roughly pro-rated
        calories = last_reading["calories_burned"] + (steps_increment * 0.04) + (1.2 / 12) # BMR + Activity
        
        # HRV fluctuates
        hrv = max(20, min(100, last_reading["hrv_ms"] + random.randint(-5, 5)))
        
        sleep = last_reading["sleep_minutes"] # Stays constant during day
    else:
        # Initial state
        heart_rate = 70
        steps = 1000
        calories = 500
        hrv = 60
        sleep = 420
    
    return {
        "heart_rate": int(heart_rate),
        "steps": int(steps),
        "calories_burned": round(calories, 2),
        "sleep_minutes": int(sleep),
        "hrv_ms": int(hrv),
        "spo2": random.choice([97, 98, 99]),
        "device_id": DEVICE_ID,
        "timestamp": now.isoformat()
    }

async def simulate():
    print(f"🚀 Starting device simulation for: {DEVICE_ID}")
    print(f"📡 Sending data to: {API_URL}")
    print("Press Ctrl+C to stop.\n")
    
    last_reading = None
    
    try:
        async with httpx.AsyncClient() as client:
            while True:
                reading = await generate_realistic_reading(last_reading)
                last_reading = reading
                
                start_time = time.time()
                try:
                    response = await client.post(API_URL, json=reading)
                    latency = (time.time() - start_time) * 1000
                    
                    if response.status_code == 200:
                        data = response.json()
                        readiness = data["readiness"]["overall_score"]
                        print(f"✅ Sent: HR={reading['heart_rate']} Steps={reading['steps']} | Readiness={readiness} ({latency:.1f}ms)")
                    else:
                        print(f"❌ Error {response.status_code}: {response.text}")
                        
                except Exception as e:
                    print(f"⚠️ Connection failed: {e}")
                
                await asyncio.sleep(INTERVAL)
                
    except KeyboardInterrupt:
        print("\n🛑 Simulation stopped.")

if __name__ == "__main__":
    asyncio.run(simulate())
