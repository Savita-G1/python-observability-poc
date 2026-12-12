# Python Observability POC

Hands-on observability lab: a Python app instrumented with OpenTelemetry,
sending telemetry through the OTel Collector to Mimir (metrics) and Tempo (traces),
visualised in Grafana. Run with Docker Compose in WSL Ubuntu.

## Run
    docker compose up -d
    python3 -m venv venv && ./venv/bin/pip install -r requirements.txt
    ./venv/bin/python main.py

## Progress
- [x] Grafana, Tempo, Mimir, OTel Collector
- [ ] Prometheus + PromQL alert rules
- [ ] Grafana RED dashboard with variables
- [ ] Loki logs with trace IDs
- [ ] CloudWatch, Splunk, Dynatrace exporters
