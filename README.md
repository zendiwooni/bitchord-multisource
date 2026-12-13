# Zendiwooni MultiSource

Backend scaffold for the BitChord addon `com.zendiwooni.bitchord.multisource`.

## Current state

- `GET /manifest.json`: addon manifest
- `GET /health`: service and provider configuration status
- `GET /search?q=...`: safe placeholder response until official provider adapters exist
- `GET /stream/{track_id}`: returns HTTP 501 until authorized playback integration exists

No provider credentials are included. No scraping, private endpoints, DRM circumvention,
audio downloading, or lossy-to-FLAC conversion is implemented.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://127.0.0.1:8000/manifest.json` and `http://127.0.0.1:8000/health`.

## Environment variables

Copy `.env.example` to `.env` and add credentials only after receiving them through
the provider's official developer/partner process. Never commit `.env`.

Qobuz and Tidal adapter code is intentionally not enabled merely by setting credentials:
the exact permitted API scopes, playback rights, territory, and current provider terms
must be verified before implementing search or playback.

Amazon Music remains disabled until official API access is granted.

## Deployment

The included `render.yaml` is a starter deployment blueprint. A free instance may sleep,
have cold starts, and change its terms/limits; treat it as a test environment, not a
reliable always-on streaming backend. Deploy only after the local health check passes.
