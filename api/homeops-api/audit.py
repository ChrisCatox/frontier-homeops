"""Append-only audit log for actuator commands.

In-memory for now; Dataverse replaces it at v0.6/v0.7 behind the same interface.
"""

from __future__ import annotations

from datetime import UTC, datetime


class AuditLog:
    def __init__(self) -> None:
        self._entries: list[dict] = []

    def record(
        self,
        *,
        actor: str,
        action: str,
        device: str,
        before: dict | None,
        after: dict | None,
        result: str,
        source: str,
    ) -> dict:
        entry = {
            "id": len(self._entries) + 1,
            "timestamp": datetime.now(UTC).isoformat(),
            "actor": actor,
            "action": action,
            "device": device,
            "before": before,
            "after": after,
            "result": result,
            "source": source,
        }
        self._entries.append(entry)
        return dict(entry)

    def entries(self) -> list[dict]:
        return [dict(e) for e in self._entries]
