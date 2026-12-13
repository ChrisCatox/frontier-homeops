# Frontier HomeOps

[![CI](https://github.com/ChrisCatox/frontier-homeops/actions/workflows/ci.yml/badge.svg)](https://github.com/ChrisCatox/frontier-homeops/actions/workflows/ci.yml)

An agentic smart-home platform demonstrating Microsoft Copilot Studio, AI agents with tool calling, Azure APIs, Power Platform (Dataverse, Power Automate), commercial IoT integration, voice, human-in-the-loop approvals and governance.

> The AI/Azure layer is the brain. Alexa, Copilot Studio and ESP32 are interfaces.

## Status

`v0.2.1`: HomeOps API with a simulated home behind a device-provider interface, attributed and audited actuator commands, and CI. See [docs/architecture.md](docs/architecture.md) and [api/homeops-api](api/homeops-api/README.md).

## Roadmap

| Release | Scope |
|---|---|
| v0.1 | Architecture + repository |
| v0.2 | HomeOps API + simulated home |
| v0.2.1 | Provider abstraction, audit log, CI, governance and security docs |
| v0.3 | Real Tuya sensor telemetry |
| v0.4 | Warmehaus integration |
| v0.5 | Copilot Studio agent + tool calling |
| v0.6 | Dataverse + Power Automate |
| v0.7 | Human approvals + audit trail |
| v0.8 | IKEA lighting integration |
| v0.9 | ESP32 HomeOps console |
| v1.0 | Agentic smart-home demonstrator |

## Repository layout

```
docs/          architecture, requirements, security, governance, responsible AI
api/           HomeOps API
agents/        HomeOps agent (Copilot Studio)
integrations/  tuya, ikea, alexa
power-platform/ flows, dataverse
edge/esp32/    ESP32 HMI (later)
tests/  demo/
```

## Workflow

Issues → branches → commits → pull requests → releases.
