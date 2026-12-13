from conftest import ACTOR


def test_rooms_listed(client):
    r = client.get("/rooms")
    assert r.status_code == 200
    assert {"id": "living-room", "name": "Living Room"} in r.json()


def test_environment_shape(client):
    body = client.get("/rooms/living-room/environment").json()
    assert body["room"] == "Living Room"
    assert body["source"] == "simulated"
    assert {"temperature", "humidity", "targetTemperature", "heating"} <= body.keys()


def test_unknown_room_404(client):
    assert client.get("/rooms/nope/environment").status_code == 404


def test_set_target_turns_heating_on(client):
    r = client.post("/heating/bedroom-radiator/target", json={"targetTemperature": 22}, headers=ACTOR)
    assert r.status_code == 200
    assert r.json()["heating"] is True


def test_target_out_of_range_rejected(client):
    r = client.post("/heating/bedroom-radiator/target", json={"targetTemperature": 80}, headers=ACTOR)
    assert r.status_code == 422


def test_unknown_heating_device_404(client):
    r = client.post("/heating/nope/target", json={"targetTemperature": 20}, headers=ACTOR)
    assert r.status_code == 404
    assert client.get("/audit").json() == []


def test_light_state(client):
    r = client.post("/lights/bedroom-light/state", json={"on": True, "brightness": 40}, headers=ACTOR)
    assert r.json()["on"] is True and r.json()["brightness"] == 40


def test_light_off_zeroes_brightness(client):
    r = client.post("/lights/bedroom-light/state", json={"on": False, "brightness": 60}, headers=ACTOR)
    assert r.json() == {"id": "bedroom-light", "room": "bedroom", "on": False, "brightness": 0, "auditId": 1}


def test_state_isolated_between_tests(client):
    # Earlier tests raised the bedroom target to 22; a fresh app must not see that.
    bedroom = next(h for h in client.get("/heating").json() if h["id"] == "bedroom-radiator")
    assert bedroom["targetTemperature"] == 18.0
    assert client.get("/audit").json() == []


def test_heating_derived_on_read(client, provider):
    provider._rooms["office"]["temperature"] = 17.0  # room cools below its 19 °C target
    office = next(h for h in client.get("/heating").json() if h["id"] == "office-radiator")
    assert office["heating"] is True
