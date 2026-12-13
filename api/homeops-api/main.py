from __future__ import annotations

from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

from audit import AuditLog
from providers import DeviceProvider, SimulatedProvider, UnknownDevice

MIN_TARGET, MAX_TARGET = 5.0, 30.0
ACTOR_HEADER = "X-HomeOps-Actor"


class TargetRequest(BaseModel):
    targetTemperature: float = Field(ge=MIN_TARGET, le=MAX_TARGET)


class LightStateRequest(BaseModel):
    on: bool
    brightness: int = Field(default=100, ge=0, le=100)


def get_provider(request: Request) -> DeviceProvider:
    return request.app.state.provider


def get_audit(request: Request) -> AuditLog:
    return request.app.state.audit


Provider = Annotated[DeviceProvider, Depends(get_provider)]
Audit = Annotated[AuditLog, Depends(get_audit)]
# Every actuator command must say who is acting (agent, user or interface).
Actor = Annotated[str, Header(alias=ACTOR_HEADER, min_length=1, max_length=100)]


def create_app(provider: DeviceProvider | None = None, audit: AuditLog | None = None) -> FastAPI:
    app = FastAPI(title="HomeOps API", version="0.2.1")
    app.state.provider = provider or SimulatedProvider()
    app.state.audit = audit or AuditLog()

    @app.get("/rooms")
    def list_rooms(p: Provider):
        return [{"id": rid, **r} for rid, r in p.rooms().items()]

    @app.get("/rooms/{room_id}/environment")
    def room_environment(room_id: str, p: Provider):
        rooms = p.rooms()
        if room_id not in rooms:
            raise HTTPException(404, f"Unknown room '{room_id}'")
        reading = p.reading(room_id)
        radiator = next((h for h in p.heating().values() if h["room"] == room_id), None)
        return {
            "room": rooms[room_id]["name"],
            **reading,
            "targetTemperature": radiator["targetTemperature"] if radiator else None,
            "heating": radiator["heating"] if radiator else False,
            "source": p.source,
        }

    @app.get("/devices")
    def list_devices(p: Provider):
        return [{"id": i, "type": "heating", **d} for i, d in p.heating().items()] + [
            {"id": i, "type": "light", **d} for i, d in p.lights().items()
        ]

    @app.get("/heating")
    def list_heating(p: Provider):
        return [{"id": i, **d} for i, d in p.heating().items()]

    @app.post("/heating/{device}/target")
    def set_heating_target(device: str, body: TargetRequest, p: Provider, log: Audit, actor: Actor):
        before = p.heating().get(device)
        if before is None:
            raise HTTPException(404, f"Unknown heating device '{device}'")
        try:
            after = p.set_heating_target(device, body.targetTemperature)
        except UnknownDevice:
            raise HTTPException(404, f"Unknown heating device '{device}'") from None
        except Exception:
            log.record(
                actor=actor,
                action="heating.setTarget",
                device=device,
                before=before,
                after=None,
                result="error",
                source=p.source,
            )
            raise
        entry = log.record(
            actor=actor,
            action="heating.setTarget",
            device=device,
            before=before,
            after=after,
            result="applied",
            source=p.source,
        )
        return {"id": device, **after, "auditId": entry["id"]}

    @app.get("/lights")
    def list_lights(p: Provider):
        return [{"id": i, **d} for i, d in p.lights().items()]

    @app.post("/lights/{device}/state")
    def set_light_state(device: str, body: LightStateRequest, p: Provider, log: Audit, actor: Actor):
        before = p.lights().get(device)
        if before is None:
            raise HTTPException(404, f"Unknown light '{device}'")
        try:
            after = p.set_light_state(device, body.on, body.brightness)
        except UnknownDevice:
            raise HTTPException(404, f"Unknown light '{device}'") from None
        except Exception:
            log.record(
                actor=actor,
                action="light.setState",
                device=device,
                before=before,
                after=None,
                result="error",
                source=p.source,
            )
            raise
        entry = log.record(
            actor=actor,
            action="light.setState",
            device=device,
            before=before,
            after=after,
            result="applied",
            source=p.source,
        )
        return {"id": device, **after, "auditId": entry["id"]}

    @app.get("/audit")
    def list_audit(log: Audit):
        return log.entries()

    return app


app = create_app()
