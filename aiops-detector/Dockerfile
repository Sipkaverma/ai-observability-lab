FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY detector.py .

ENV PYTHONUNBUFFERED=1
ENV PROMETHEUS_URL=http://prometheus:9090/api/v1/query
ENV SCRAPE_INTERVAL=5
ENV BASELINE_SAMPLES=12

CMD ["python", "-u", "detector.py"]