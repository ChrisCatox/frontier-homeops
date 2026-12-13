# Security

## Current state (v0.2.1)

The API runs locally with simulated devices. It has no authentication and must not be exposed to a network. No vendor credentials exist in the repository.

## Secrets

- No credentials in source, ever. `.env` and `*.local` are git-ignored for local development only.
- Tuya cloud credentials (Access ID and Secret) are stored in Azure Key Vault once the API is hosted, and read through a managed identity.
- Use a Tuya cloud project scoped to this home's devices only, with the minimum API services enabled.

## Authentication (before v0.5)

Copilot Studio needs a public HTTPS endpoint, so a hosting release comes before the agent:

- Host on Azure Container Apps or App Service, HTTPS only.
- Authenticate callers with Entra ID (OAuth 2.0 client credentials for Copilot Studio). An API key held in Key Vault is the fallback if Entra ID setup blocks progress.
- Derive the audit `actor` from the authenticated identity instead of the self-declared header.

## Input bounds

All write endpoints validate values at the API boundary (temperature 5 to 30 °C, brightness 0 to 100), so a misbehaving agent or interface cannot request an unsafe value.

## Edge devices

The ESP32 console and Alexa are clients of the API and hold no vendor credentials. Each will get its own identity, so its commands can be attributed and revoked independently.
