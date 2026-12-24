"""Rhythm Capture reading service: sheet-music photo in, MusicXML out.

The recognition itself is homr (https://github.com/liebharc/homr, AGPL-3.0), run unchanged
as a command for each request. This file only receives the upload, runs homr in a temporary
folder and returns the MusicXML it wrote. Nothing is kept after the answer is sent.
"""

import asyncio
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from datetime import date

from starlette.applications import Starlette
from starlette.exceptions import HTTPException
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

MAX_BYTES = 15 * 1024 * 1024
TIMEOUT_SECONDS = int(os.environ.get("READ_TIMEOUT", "150"))
TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "application/pdf": ".pdf",
}
# The site, its Cloudflare previews and local testing.
ORIGINS = os.environ.get(
    "ALLOWED_ORIGINS_REGEX",
    r"https://(www\.)?nirmaromclarinet\.com|https://[a-z0-9-]+\.nirmaromclarinet\.pages\.dev|http://(localhost|127\.0\.0\.1)(:\d+)?",
)
SOURCE = "https://github.com/niromaro/rhythm-capture-omr"

# Spending guard. Cloud Run bills only while a request runs, and the free tier covers about
# 3,000 seconds a day for a 2 CPU / 2 GiB service. The counters live in memory: they reset when
# the service sleeps, but a flood of requests keeps it awake, so they hold when they matter.
DAILY_SECONDS = float(os.environ.get("DAILY_SECONDS", "2500"))
PER_VISITOR = int(os.environ.get("PER_VISITOR", "40"))
_lock = threading.Lock()
_usage = {"day": None, "seconds": 0.0, "visitors": {}}


def _today():
    if _usage["day"] != date.today():
        _usage.update(day=date.today(), seconds=0.0, visitors={})
    return _usage


def _visitor(request):
    forwarded = request.headers.get("x-forwarded-for", "")
    # Cloud Run appends the real client address as the last entry; earlier ones are sent by the caller.
    return forwarded.split(",")[-1].strip() or (request.client.host if request.client else "")


def _admit(visitor):
    with _lock:
        usage = _today()
        if usage["seconds"] >= DAILY_SECONDS:
            raise HTTPException(429, detail="The reader is resting for today. Try again tomorrow.")
        if usage["visitors"].get(visitor, 0) >= PER_VISITOR:
            raise HTTPException(429, detail="You reached today's limit of photo readings. Try again tomorrow.")
        usage["visitors"][visitor] = usage["visitors"].get(visitor, 0) + 1


def _spent(seconds):
    with _lock:
        _today()["seconds"] += seconds


async def health(_request):
    with _lock:
        used = round(_today()["seconds"])
    return JSONResponse({"status": "ok", "engine": "homr", "source": SOURCE,
                         "seconds_today": used, "daily_seconds": DAILY_SECONDS})


async def read(request: Request):
    kind = request.headers.get("content-type", "").split(";")[0].strip().lower()
    suffix = TYPES.get(kind)
    if not suffix:
        raise HTTPException(415, detail="Send a JPG, PNG, WebP or PDF file.")
    body = await request.body()
    if not body:
        raise HTTPException(400, "The file is empty.")
    if len(body) > MAX_BYTES:
        raise HTTPException(413, "The file is larger than 15 MB.")

    _admit(_visitor(request))
    started = time.monotonic()
    try:
        return await asyncio.to_thread(_run, body, suffix)
    finally:
        _spent(time.monotonic() - started)


def _run(body, suffix):
    with tempfile.TemporaryDirectory() as folder:
        source = os.path.join(folder, "score" + suffix)
        with open(source, "wb") as handle:
            handle.write(body)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "homr.main", "--no-title", source],
                cwd=folder, capture_output=True, text=True, timeout=TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired:
            raise HTTPException(504, detail="Reading took too long. Try a photo of fewer lines.")
        output = os.path.join(folder, "score.musicxml")
        if result.returncode != 0 or not os.path.exists(output):
            tail = (result.stderr or "").strip().splitlines()[-3:]
            print("homr failed:", *tail, sep="\n", file=sys.stderr)
            raise HTTPException(422, "No music could be read from this file.")
        with open(output, "rb") as handle:
            xml = handle.read()

    if not re.search(rb"<note\b", xml):
        raise HTTPException(422, "No notes were found in this file.")
    return Response(xml, media_type="application/vnd.recordare.musicxml+xml",
                    headers={"Cache-Control": "no-store", "X-Source-Code": SOURCE})


async def plain_error(_request, error: HTTPException):
    return JSONResponse({"error": error.detail}, status_code=error.status_code)


app = Starlette(
    routes=[Route("/", health), Route("/read", read, methods=["POST"])],
    middleware=[Middleware(CORSMiddleware, allow_origin_regex=ORIGINS, allow_methods=["GET", "POST"],
                           allow_headers=["Content-Type"], max_age=86400)],
    exception_handlers={HTTPException: plain_error},
)
