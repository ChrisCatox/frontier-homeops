# HomeOps API

FastAPI service exposing the home as vendor-independent endpoints. Devices sit behind a `DeviceProvider` (`providers.py`); v0.2.1 ships `SimulatedProvider` (`"source": "simulated"`). Tuya and IKEA providers implement the same protocol.

```
cd api/homeops-api
pip install -r requirements.txt
uvicorn main:app --reload
```

OpenAPI docs: http://127.0.0.1:8000/docs (spec at `/openapi.json`, importable into Copilot Studio).

## Writes

Actuator commands need an `X-HomeOps-Actor` header and are written to the audit log (`GET /audit`):

```
curl -X POST localhost:8000/heating/bedroom-radiator/target \
  -H 'X-HomeOps-Actor: chris' -H 'Content-Type: application/json' \
  -d '{"targetTemperature": 21}'
```

Target temperatures are bounded to 5 to 30 °C. See [docs/governance.md](../../docs/governance.md).

## Development

From the repo root:

```
pip install -r api/homeops-api/requirements-dev.txt
ruff check . && ruff format --check .
pytest
```
