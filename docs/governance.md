# Governance

## Attribution

Every actuator command (`POST /heating/{device}/target`, `POST /lights/{device}/state`) must carry an `X-HomeOps-Actor` header naming who is acting: an agent (`copilot-studio:homeops-agent`), an interface (`alexa`, `esp32-console`) or a person. Requests without it are rejected with `422` and change nothing.

The header is a self-declared label, not authentication. Once the API is hosted (see [security.md](security.md)), the actor will be taken from the authenticated identity and the header will be used only to name the interface the call came through.

## Audit trail

Each accepted command writes one append-only entry:

| Field | Meaning |
|---|---|
| `id` | Sequential entry id, returned to the caller as `auditId` |
| `timestamp` | UTC, ISO 8601 |
| `actor` | From `X-HomeOps-Actor` |
| `action` | `heating.setTarget` or `light.setState` |
| `device` | Device id |
| `before` / `after` | Device state either side of the change (`after` is `null` on error) |
| `result` | `applied` or `error` |
| `source` | Provider that executed it (`simulated`, later `tuya`, `ikea`) |

Requests rejected by validation (unknown device, out-of-bounds value, missing actor) are not executed and are not logged as changes. `GET /audit` returns the log.

Storage is in-memory as of v0.2.1 and is lost on restart. It moves to Dataverse at v0.6, behind the same interface.

## Policy bounds

- Radiator targets are limited to 5 to 30 °C at the API, regardless of caller.
- Light brightness is 0 to 100; switching a light off sets brightness to 0.

## Human approval (planned)

- v0.5: commands outside a narrower comfort policy return `requiresApproval` instead of executing.
- v0.7: approvals handled through Power Automate, with the approver recorded on the audit entry.
