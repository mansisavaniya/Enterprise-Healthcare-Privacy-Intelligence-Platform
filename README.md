
# Enterprise Healthcare Privacy Intelligence Platform — Starter (5‑hour assessment)

Minimal, human-written starter demonstrating:
- FastAPI service: redact/pseudonymize/DP endpoints
- Privacy lib: rules, format-preserving masking, HMAC pseudonyms, DP utilities, audit log
- Worker stub for streaming
- Docker compose for API + Redis + Postgres (Kafka optional)

## Quick start
### Local
```
cd services/api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```
Open http://127.0.0.1:8000/docs

### Docker
```
docker compose -f infra/docker-compose.yml up --build
```

## Layout
```
infra/docker-compose.yml
libs/privacy/{__init__.py, redaction.py, pseudonym.py, dp.py, audit.py, fhir.py}
services/api/{main.py, config.py, requirements.txt, Dockerfile}
services/worker/worker.py
tests/test_redaction.py
sample_data/sample.txt
scripts/run_local.sh
```
