from fastapi import FastAPI, HTTPException
from prometheus_fastapi_instrumentator import Instrumentator
import random
import time

app = FastAPI(title="AIOps Target Service")

# Automatically exposes /metrics endpoint for Prometheus
Instrumentator().instrument(app).expose(app)

@app.get("/")
def read_root():
    return {"status": "healthy", "service": "aiops-target-app"}

@app.get("/api/data")
def get_data():
    # Normal latency simulation
    time.sleep(random.uniform(0.05, 0.2))
    return {"data": "sample_payload", "latency": "normal"}

@app.get("/api/error")
def trigger_error():
    # Simulates an application failure (HTTP 500) for anomaly detection
    raise HTTPException(status_code=500, detail="Simulated Internal Server Error")

@app.get("/api/cpu-spike")
def trigger_cpu_spike():
    # Simulates a short CPU spike
    start = time.time()
    while time.time() - start < 1.5:
        _ = 123456 * 654321
    return {"status": "cpu_spike_completed"}