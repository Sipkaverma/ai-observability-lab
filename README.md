# AI Observability Lab (AIOps Anomaly Detection)

An end-to-end containerized AIOps pipeline that monitors a FastAPI microservice using **Prometheus** and **Grafana**, and detects real-time CPU & HTTP 5xx anomalies using **scikit-learn's Isolation Forest** with optional webhook alerting and cooldown deduplication.

## Architecture

![flow diagram](mermaid-diagram-2026-12-23-093248.png)

## Tech Stack
* **Microservice:** FastAPI (`target-app`) with `prometheus-fastapi-instrumentator`
* **Observability:** Prometheus (metrics scraping) + Grafana (live time-series dashboards)
* **ML / AIOps:** Python 3.11, `scikit-learn` (`IsolationForest`), NumPy
* **Orchestration:** Docker Compose (single-command deployment)

## Quickstart

```bash
git clone [https://github.com/Sipkaverma/ai-observability-lab.git](https://github.com/Sipkaverma/ai-observability-lab.git)
cd ai-observability-lab
docker compose up -d --build
```

### Services & Ports
| Service | URL / Port | Purpose |
| :--- | :--- | :--- |
| `target-app` | `http://localhost:8000` | FastAPI app with `/metrics`, `/api/error`, `/api/cpu-spike` |
| `prometheus` | `http://localhost:9090` | Scrapes metrics every 5s |
| `grafana` | `http://localhost:3000` | Live RPS, 5xx Error Rate, and CPU dashboards |
| `aiops-detector` | Container logs | Trains baseline & flags anomalies in real time |

## Environment Variables (`aiops-detector`)
| Variable | Default | Description |
| :--- | :--- | :--- |
| `PROMETHEUS_URL` | `http://prometheus:9090/api/v1/query` | Prometheus HTTP query API |
| `SCRAPE_INTERVAL` | `5` | Polling interval in seconds |
| `BASELINE_SAMPLES` | `12` | Normal samples collected before fitting Isolation Forest |
| `ALERT_WEBHOOK_URL` | *(empty)* | Optional Slack/Discord/HTTP webhook endpoint |
| `ALERT_COOLDOWN_SECONDS` | `60` | Deduplication window to prevent alert spam |

## Verification & Anomaly Simulation

1. **Watch live detector logs:**
   ```bash
   docker compose logs -f aiops-detector
   ```
2. **Wait ~60 seconds** for baseline training (`12` samples × `5s`).
3. **Trigger a fault / spike:**
   * HTTP 500 errors: hit `http://localhost:8000/api/error` (6–8 times)
   * CPU spike: hit `http://localhost:8000/api/cpu-spike`
4. **Expected output:**
   ```text
   aiops-detector | [ALERT - ANOMALY DETECTED] CPU: 0.081455 | 5xx Errors: 0.000000 | Score: -0.1883
   aiops-detector | [OK] Normal | CPU: 0.001636 | 5xx Errors: 0.000000 | Score: 0.0069
   ```

## Screenshots

### Grafana Live Dashboard (RPS, 5xx Errors, CPU Spike)
![Grafana Dashboard](image.png)

### Containerized Anomaly Detection Logs
![Anomaly Alert Logs](image-1.png)

### Prometheus Target Health
![Prometheus Targets](image-2.png)