"""Device providers: the seam between the HomeOps API and real or simulated devices.

The API only talks to a DeviceProvider. Vendor integrations (Tuya, IKEA DIRIGERA)
implement the same protocol, so routes never change when a vendor is added.
"""

from __future__ import annotations

import copy
from typing import Protocol


class UnknownDevice(KeyError):
    """Raised when a provider does not know a room or device id."""


class DeviceProvider(Protocol):
    source: str

    def rooms(self) -> dict[str, dict]: ...

    def reading(self, room_id: str) -> dict: ...

    def heating(self) -> dict[str, dict]: ...

    def set_heating_target(self, device_id: str, target: float) -> dict: ...

    def lights(self) -> dict[str, dict]: ...

    def set_light_state(self, device_id: str, on: bool, brightness: int) -> dict: ...


_SEED = {
    "rooms": {
        "living-room": {"name": "Living Room", "temperature": 18.4, "humidity": 52},
        "bedroom": {"name": "Bedroom", "temperature": 18.7, "humidity": 49},
        "office": {"name": "Office", "temperature": 19.8, "humidity": 47},
    },
    "heating": {
        "living-room-radiator": {"room": "living-room", "targetTemperature": 20.0},
        "bedroom-radiator": {"room": "bedroom", "targetTemperature": 18.0},
        "office-radiator": {"room": "office", "targetTemperature": 19.0},
    },
    "lights": {
        "living-room-light": {"room": "living-room", "on": False, "brightness": 0},
        "bedroom-light": {"room": "bedroom", "on": False, "brightness": 0},
    },
}


class SimulatedProvider:
    """In-memory home. Each instance starts from a fresh copy of the seed state."""

    source = "simulated"

    def __init__(self) -> None:
        state = copy.deepcopy(_SEED)
        self._rooms = state["rooms"]
        self._heating = state["heating"]
        self._lights = state["lights"]

    def rooms(self) -> dict[str, dict]:
        return {rid: {"name": r["name"]} for rid, r in self._rooms.items()}

    def reading(self, room_id: str) -> dict:
        if room_id not in self._rooms:
            raise UnknownDevice(room_id)
        r = self._rooms[room_id]
        return {"temperature": r["temperature"], "humidity": r["humidity"]}

    def heating(self) -> dict[str, dict]:
        # Calling-for-heat is derived on every read, so it never goes stale
        # when the room temperature changes.
        return {
            did: {**h, "heating": self._rooms[h["room"]]["temperature"] < h["targetTemperature"]}
            for did, h in self._heating.items()
        }

    def set_heating_target(self, device_id: str, target: float) -> dict:
        if device_id not in self._heating:
            raise UnknownDevice(device_id)
        self._heating[device_id]["targetTemperature"] = target
        return self.heating()[device_id]

    def lights(self) -> dict[str, dict]:
        return copy.deepcopy(self._lights)

    def set_light_state(self, device_id: str, on: bool, brightness: int) -> dict:
        if device_id not in self._lights:
            raise UnknownDevice(device_id)
        self._lights[device_id].update(on=on, brightness=brightness if on else 0)
        return dict(self._lights[device_id])
