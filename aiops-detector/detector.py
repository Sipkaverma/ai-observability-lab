import os
import time
import requests
import numpy as np
from sklearn.ensemble import IsolationForest

PROMETHEUS_URL = os.getenv("PROMETHEUS_URL", "http://localhost:9090/api/v1/query")
SCRAPE_INTERVAL = int(os.getenv("SCRAPE_INTERVAL", "5"))
BASELINE_SAMPLES = int(os.getenv("BASELINE_SAMPLES", "12"))
ALERT_WEBHOOK_URL = os.getenv("ALERT_WEBHOOK_URL", "").strip()
ALERT_COOLDOWN_SECONDS = int(os.getenv("ALERT_COOLDOWN_SECONDS", "60"))

last_alert_sent_at = 0.0

def send_webhook_alert(cpu, errors, score):
    global last_alert_sent_at
    if not ALERT_WEBHOOK_URL:
        return
    now = time.monotonic()
    if now - last_alert_sent_at < ALERT_COOLDOWN_SECONDS:
        return

    payload = {
        "service": "aiops-detector",
        "status": "ALERT",
        "cpu_rate": cpu,
        "error_5xx_rate": errors,
        "score": score,
        # Discord/Slack-compatible fallback text:
        "content": f"[ALERT - ANOMALY DETECTED] CPU={cpu:.6f} 5xx={errors:.6f} Score={score:.4f}",
    }
    try:
        resp = requests.post(ALERT_WEBHOOK_URL, json=payload, timeout=3)
        resp.raise_for_status()
        last_alert_sent_at = now
    except Exception as e:
        print(f"[WARN] Webhook delivery failed: {e}")

def fetch_metric(query):
    try:
        resp = requests.get(PROMETHEUS_URL, params={"query": query}, timeout=5)
        result = resp.json().get("data", {}).get("result", [])
        if not result:
            return 0.0
        return float(result[0]["value"][1])
    except Exception as e:
        print(f"[ERROR] Prometheus query failed: {e}")
        return 0.0

def get_current_features():
    cpu = fetch_metric("rate(process_cpu_seconds_total[1m])")
    errors = fetch_metric('rate(http_requests_total{status="5xx"}[1m])')
    return [cpu, errors]

print("=== AIOps Anomaly Detector Started ===")
print(f"[1/2] Collecting {BASELINE_SAMPLES} baseline samples (every {SCRAPE_INTERVAL}s)...")

baseline_data = []
for i in range(BASELINE_SAMPLES):
    sample = get_current_features()
    baseline_data.append(sample)
    print(f"  Sample {i+1}/{BASELINE_SAMPLES} -> CPU: {sample[0]:.6f} | 5xx Errors: {sample[1]:.6f}")
    time.sleep(SCRAPE_INTERVAL)

# Train Isolation Forest on baseline
X_train = np.array(baseline_data)
model = IsolationForest(contamination=0.1, random_state=42)
model.fit(X_train)

print("\n[2/2] Model trained! Monitoring live metrics for anomalies...\n")

try:
    while True:
        current = get_current_features()
        X_live = np.array([current])
        prediction = model.predict(X_live)[0]  # 1 = Normal, -1 = Anomaly
        score = model.decision_function(X_live)[0]

        if prediction == -1:
            print(f"[ALERT - ANOMALY DETECTED] CPU: {current[0]:.6f} | 5xx Errors: {current[1]:.6f} | Score: {score:.4f}")
            send_webhook_alert(current[0], current[1], float(score))
        else:
            print(f"[OK] Normal | CPU: {current[0]:.6f} | 5xx Errors: {current[1]:.6f} | Score: {score:.4f}")

        time.sleep(SCRAPE_INTERVAL)
except KeyboardInterrupt:
    print("\nDetector stopped.")