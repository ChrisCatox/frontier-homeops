import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "api" / "homeops-api"))

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402

client = TestClient(app)


def test_rooms_listed():
    r = client.get("/rooms")
    assert r.status_code == 200
    assert {"id": "living-room", "name": "Living Room"} in r.json()


def test_environment_shape():
    body = client.get("/rooms/living-room/environment").json()
    assert body["room"] == "Living Room"
    assert body["source"] == "simulated"
    assert {"temperature", "humidity", "targetTemperature", "heating"} <= body.keys()


def test_unknown_room_404():
    assert client.get("/rooms/nope/environment").status_code == 404


def test_set_target_turns_heating_on():
    r = client.post("/heating/bedroom-radiator/target", json={"targetTemperature": 22})
    assert r.status_code == 200
    assert r.json()["heating"] is True


def test_target_out_of_range_rejected():
    r = client.post("/heating/bedroom-radiator/target", json={"targetTemperature": 80})
    assert r.status_code == 422


def test_light_state():
    r = client.post("/lights/bedroom-light/state", json={"on": True, "brightness": 40})
    assert r.json()["on"] is True and r.json()["brightness"] == 40
