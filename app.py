import os
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

APP_ID = "com.zendiwooni.bitchord.multisource"
APP_NAME = "Zendiwooni MultiSource"
VERSION = "1.0.0"

app = FastAPI(title=APP_NAME, version=VERSION)

PROVIDERS = {
    "qobuz": {
        "enabled": bool(os.getenv("QOBUZ_APP_ID") and os.getenv("QOBUZ_APP_SECRET")),
        "status": "credentials_required",
    },
    "amazon": {
        "enabled": False,
        "status": "official_api_access_not_configured",
    },
    "tidal": {
        "enabled": bool(os.getenv("TIDAL_CLIENT_ID") and os.getenv("TIDAL_CLIENT_SECRET")),
        "status": "oauth_credentials_required",
    },
}

class SearchResult(BaseModel):
    id: str
    provider: str
    title: str
    artist: Optional[str] = None
    album: Optional[str] = None
    duration: Optional[int] = None
    quality: Optional[str] = None
    streamable: bool = False

@app.get("/manifest.json")
def manifest():
    return {
        "id": APP_ID,
        "name": APP_NAME,
        "version": VERSION,
        "resources": ["search", "stream"],
        "allowDownloads": 0,
        "settings": [
            {
                "key": "quality",
                "type": "select",
                "label": "Audio Quality",
                "options": [
                    {"value": "max", "label": "Best available"},
                    {"value": "hires", "label": "Hi-Res"},
                    {"value": "lossless", "label": "Lossless"},
                    {"value": "high", "label": "High"},
                ],
                "default": "max",
            },
            {
                "key": "providers",
                "type": "multiselect",
                "label": "Music Sources",
                "options": [
                    {"value": "qobuz", "label": "Qobuz"},
                    {"value": "amazon", "label": "Amazon Music"},
                    {"value": "tidal", "label": "Tidal"},
                ],
                "default": ["qobuz", "amazon", "tidal"],
            },
        ],
    }

@app.get("/health")
def health():
    return {
        "ok": True,
        "app": APP_ID,
        "version": VERSION,
        "providers": PROVIDERS,
        "note": "Provider search/stream adapters are intentionally inactive until official access is configured.",
    }

@app.get("/search")
def search(
    q: str = Query(..., min_length=1),
    provider: Optional[str] = None,
    quality: str = "max",
):
    selected = [provider] if provider else ["qobuz", "amazon", "tidal"]
    unknown = set(selected) - set(PROVIDERS)
    if unknown:
        raise HTTPException(status_code=400, detail=f"Unknown provider(s): {', '.join(sorted(unknown))}")

    # Do not scrape consumer sites, reuse private app endpoints, or fabricate audio URLs.
    # Real provider adapters should be implemented only against documented, authorized APIs.
    return {
        "query": q,
        "quality_requested": quality,
        "results": [],
        "providers": {
            name: {
                **PROVIDERS[name],
                "message": "Not connected: official credentials/API access are required."
            }
            for name in selected
        },
    }

@app.get("/stream/{track_id}")
def stream(track_id: str):
    # This endpoint must later resolve a provider-authorized playback URL/token.
    # It must never return a guessed URL, scrape a stream, or convert lossy audio to FLAC.
    raise HTTPException(
        status_code=501,
        detail="Streaming adapter is not configured. No audio URL is available."
    )
