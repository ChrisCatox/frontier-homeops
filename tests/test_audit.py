import pytest

from conftest import ACTOR


@pytest.mark.parametrize(
    "path,body",
    [
        ("/heating/bedroom-radiator/target", {"targetTemperature": 21}),
        ("/lights/bedroom-light/state", {"on": True}),
    ],
)
def test_write_without_actor_rejected(client, path, body):
    assert client.post(path, json=body).status_code == 422
    assert client.get("/audit").json() == []


def test_heating_change_audited(client):
    r = client.post("/heating/bedroom-radiator/target", json={"targetTemperature": 21}, headers=ACTOR)
    [entry] = client.get("/audit").json()
    assert r.json()["auditId"] == entry["id"]
    assert entry["actor"] == "pytest"
    assert entry["action"] == "heating.setTarget"
    assert entry["device"] == "bedroom-radiator"
    assert entry["before"]["targetTemperature"] == 18.0
    assert entry["after"]["targetTemperature"] == 21.0
    assert entry["result"] == "applied"
    assert entry["source"] == "simulated"


def test_rejected_value_not_audited_as_applied(client):
    client.post("/heating/bedroom-radiator/target", json={"targetTemperature": 80}, headers=ACTOR)
    assert client.get("/audit").json() == []


def test_provider_failure_audited_as_error(client, provider, monkeypatch):
    def boom(*_):
        raise RuntimeError("vendor cloud unavailable")

    monkeypatch.setattr(provider, "set_light_state", boom)
    with pytest.raises(RuntimeError):
        client.post("/lights/bedroom-light/state", json={"on": True}, headers=ACTOR)
    [entry] = client.get("/audit").json()
    assert entry["result"] == "error" and entry["after"] is None
