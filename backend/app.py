"""FastAPI server. Run from the project root:  uvicorn backend.app:app --reload"""

import json
import os
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .pipeline import DISCLAIMER, MESSAGES, MODEL, PipelineError, provider, run_pipeline
from .mock import mock_response
from .kits import KITS, kit_items

app = FastAPI(title="BurnGuard")

# The mobile app (and its web build) call this API from other origins.
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
                   allow_methods=["GET", "POST"], allow_headers=["*"])

# Simple per-IP limit so a public deployment can't run up the Anthropic bill.
import time  # noqa: E402
from collections import defaultdict, deque  # noqa: E402
RATE = int(os.getenv("RATE_PER_HOUR", "20"))
_hits: dict = defaultdict(deque)

def _allow(ip: str) -> bool:
    now, q = time.time(), _hits[ip]
    while q and now - q[0] > 3600:
        q.popleft()
    if len(q) >= RATE:
        return False
    q.append(now)
    return True
FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
MOCK = os.getenv("MOCK", "0") == "1"
if (FRONTEND / "img").is_dir():
    app.mount("/img", StaticFiles(directory=FRONTEND / "img"), name="img")
if (FRONTEND / "pwa").is_dir():
    app.mount("/pwa", StaticFiles(directory=FRONTEND / "pwa"), name="pwa")
ALLOWED = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_BYTES = 8 * 1024 * 1024


async def _read(upload: UploadFile) -> tuple[bytes, str]:
    if upload.content_type not in ALLOWED:
        raise HTTPException(400, f"Unsupported image type: {upload.content_type}")
    data = await upload.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Image too large (8 MB max)")
    return data, upload.content_type


@app.get("/health")
def health():
    return {"ok": True, "mock": MOCK, "provider": provider(), "model": MODEL}


@app.get("/")
def index():
    return FileResponse(FRONTEND / "index.html")


@app.post("/api/guide")
async def guide(request: Request, wound_image: UploadFile = File(...), kit_image: UploadFile | None = File(None),
                context: str = Form("{}"), kit_preset: str = Form("")):
    if not _allow(request.client.host if request.client else "?"):
        raise HTTPException(429, "Too many requests. Please wait a little and try again.")
    wound = await _read(wound_image)
    kit = await _read(kit_image) if kit_image and kit_image.filename else None
    try:
        ctx = json.loads(context)
    except json.JSONDecodeError:
        raise HTTPException(400, "context must be JSON")
    if MOCK:
        return mock_response(kit is None, kit_preset or None)
    try:
        return await run_pipeline(wound, kit, ctx, preset=kit_preset or None)
    except PipelineError as e:
        print(f"[guide] error {e.code}: {e}", flush=True)  # full detail goes to the Render logs
        return {"status": "error", "code": e.code, "message": e.user_message, "detail": str(e),
                "disclaimer": DISCLAIMER}
    except Exception as e:  # anything else still gets a clear answer instead of a bare 500
        print(f"[guide] unexpected error: {e!r}", flush=True)
        return {"status": "error", "code": "unknown", "message": MESSAGES["unknown"], "detail": repr(e),
                "disclaimer": DISCLAIMER}


@app.get("/api/kits")
def kits():
    """The reference kit catalog, with included kits flattened."""
    return {kid: {**{k: v for k, v in k_.items() if k != "items"}, "items": kit_items(kid)}
            for kid, k_ in KITS.items()}
