from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="HomeOps API", version="0.2.0")

MIN_TARGET, MAX_TARGET = 5.0, 30.0

ROOMS = {
    "living-room": {"name": "Living Room", "temperature": 18.4, "humidity": 52},
    "bedroom": {"name": "Bedroom", "temperature": 18.7, "humidity": 49},
    "office": {"name": "Office", "temperature": 19.8, "humidity": 47},
}

HEATING = {
    "living-room-radiator": {"room": "living-room", "targetTemperature": 20.0, "heating": True},
    "bedroom-radiator": {"room": "bedroom", "targetTemperature": 18.0, "heating": False},
    "office-radiator": {"room": "office", "targetTemperature": 19.0, "heating": False},
}

LIGHTS = {
    "living-room-light": {"room": "living-room", "on": False, "brightness": 0},
    "bedroom-light": {"room": "bedroom", "on": False, "brightness": 0},
}


class TargetRequest(BaseModel):
    targetTemperature: float = Field(ge=MIN_TARGET, le=MAX_TARGET)


class LightStateRequest(BaseModel):
    on: bool
    brightness: int = Field(default=100, ge=0, le=100)


def _room_or_404(room_id: str) -> dict:
    if room_id not in ROOMS:
        raise HTTPException(404, f"Unknown room '{room_id}'")
    return ROOMS[room_id]


def _environment(room_id: str) -> dict:
    room = _room_or_404(room_id)
    radiator = next((h for h in HEATING.values() if h["room"] == room_id), None)
    return {
        "room": room["name"],
        "temperature": room["temperature"],
        "humidity": room["humidity"],
        "targetTemperature": radiator["targetTemperature"] if radiator else None,
        "heating": radiator["heating"] if radiator else False,
        "source": "simulated",
    }


@app.get("/rooms")
def list_rooms():
    return [{"id": rid, "name": r["name"]} for rid, r in ROOMS.items()]


@app.get("/rooms/{room_id}/environment")
def room_environment(room_id: str):
    return _environment(room_id)


@app.get("/devices")
def list_devices():
    return [{"id": i, "type": "heating", **d} for i, d in HEATING.items()] + [
        {"id": i, "type": "light", **d} for i, d in LIGHTS.items()
    ]


@app.get("/heating")
def list_heating():
    return [{"id": i, **d} for i, d in HEATING.items()]


@app.post("/heating/{device}/target")
def set_heating_target(device: str, body: TargetRequest):
    if device not in HEATING:
        raise HTTPException(404, f"Unknown heating device '{device}'")
    h = HEATING[device]
    h["targetTemperature"] = body.targetTemperature
    h["heating"] = ROOMS[h["room"]]["temperature"] < body.targetTemperature
    return {"id": device, **h}


@app.get("/lights")
def list_lights():
    return [{"id": i, **d} for i, d in LIGHTS.items()]


@app.post("/lights/{device}/state")
def set_light_state(device: str, body: LightStateRequest):
    if device not in LIGHTS:
        raise HTTPException(404, f"Unknown light '{device}'")
    LIGHTS[device]["on"] = body.on
    LIGHTS[device]["brightness"] = body.brightness if body.on else 0
    return {"id": device, **LIGHTS[device]}
