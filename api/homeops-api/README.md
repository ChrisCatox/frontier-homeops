# HomeOps API

FastAPI service exposing the home as vendor-independent endpoints. v0.2 uses simulated data (`"source": "simulated"`).

```
cd api/homeops-api
pip install -r requirements.txt
uvicorn main:app --reload
```

OpenAPI docs: http://127.0.0.1:8000/docs (spec at `/openapi.json`, importable into Copilot Studio).

Tests: `python -m pytest tests` from the repo root.

Target temperatures are bounded to 5–30 °C.
