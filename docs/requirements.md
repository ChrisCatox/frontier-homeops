# Requirements

- Work end to end without physical hardware (simulated home first).
- Interfaces (Alexa, Copilot Studio, ESP32) contain no smart-home logic; they call the HomeOps API.
- Every actuator command is attributable and recorded.
- Risky actions require human approval.
- Devices are vendor-independent behind the API.
