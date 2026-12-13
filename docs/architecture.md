# Architecture

## Principle

The AI/Azure layer is the brain. Voice, chat and display surfaces are interchangeable interfaces.

```
        Alexa        Copilot Studio     HomeOps Display (ESP32, later)
          └──────────────┼──────────────────┘
                         ▼
                  HomeOps Agent
                         │  tool / API calls
                         ▼
                   Azure API Layer
          ┌──────────────┼───────────────┐
          ▼              ▼               ▼
       Devices        Dataverse      Power Automate
     (Tuya, IKEA,
      future)
```

## Devices

- Warmehaus Wi-Fi radiators (Smart Life / Tuya, 2.4 GHz)
- Wi-Fi temperature/humidity sensor (Smart Life / Tuya) – one to validate first
- IKEA lighting via DIRIGERA (integration path to be determined)
- Alexa as a voice interface

## HomeOps API

```
GET  /rooms
GET  /rooms/{id}/environment
GET  /devices
GET  /heating
POST /heating/{device}/target
GET  /lights
POST /lights/{device}/state
GET  /audit
```

Routes call a `DeviceProvider` interface, never a vendor SDK directly. Write endpoints require an `X-HomeOps-Actor` header and record an audit entry (see [governance.md](governance.md)).

Example response:

```json
{ "room": "Living Room", "temperature": 18.4, "humidity": 52, "targetTemperature": 20, "heating": true, "source": "simulated" }
```

## Phases

1. GitHub foundation
2. HomeOps API with simulated data
3. Real Tuya sensor telemetry (success: API returns real, non-simulated readings)
4. Warmehaus control
5. Copilot Studio agent
6. Human-in-the-loop approvals
7. Power Platform (Dataverse, Power Automate, Power BI)
8. IKEA lighting
9. Multi-agent (Orchestrator, Climate, Lighting, Energy) – only if justified
10. ESP32 display
11. Voice (Alexa and device microphone)

## Open questions

- Does the chosen sensor expose temperature/humidity data points via the Tuya cloud API?
- Can Warmehaus radiators be controlled through the same Tuya integration?
- Programmatic integration path for the IKEA DIRIGERA setup.
