from __future__ import annotations

import base64
import os
import re
import shutil
import subprocess
import uuid
from decimal import Decimal
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .providers.common.media import ImageInput

IMAGE_MB_LIMIT = 10
INLINE_TOTAL_LIMIT = 40_000_000


def _mime(header: bytes) -> str:
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if header.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        return "image/webp"
    raise ValueError("Local image must be a PNG, JPEG, or WebP file")


def image_record(project: Path, role: str, source: str) -> dict[str, Any]:
    if source.startswith("env:"):
        name = source[4:]
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
            raise ValueError("Use env:NAME with a valid image URL environment variable name")
        return {"role": role, "url_env": name}
    if "://" in source or source.startswith("data:"):
        raise ValueError("Use a local image path or env:NAME; raw URLs and data URIs are not stored")
    path = (project / Path(source).expanduser()).resolve()
    with path.open("rb") as image:
        _mime(image.read(12))
    try:
        stored = path.relative_to(project.resolve()).as_posix()
    except ValueError:
        stored = str(path)
    return {"role": role, "path": stored}


def resolve_images(project: Path, records: list[dict[str, Any]]) -> tuple[ImageInput, ...]:
    inputs = []
    inline_bytes = 0
    for record in records:
        if "url_env" in record:
            name = record["url_env"]
            url = os.environ.get(name, "")
            try:
                parts = urlsplit(url)
                valid = parts.scheme in {"https", "http", "oss", "asset"} and parts.netloc and not any(c.isspace() for c in url)
            except ValueError:
                valid = False
            if not valid:
                raise ValueError(f"Set {name} to a provider-accessible image URL or asset URI")
        else:
            path = project / record["path"]
            with path.open("rb") as image:
                data = image.read(IMAGE_MB_LIMIT * 1_000_000 + 1)
            if len(data) > IMAGE_MB_LIMIT * 1_000_000:
                raise ValueError(f"Local images over {IMAGE_MB_LIMIT} MB require a provider-accessible URL via env:NAME")
            inline_bytes += len(data)
            if inline_bytes > INLINE_TOTAL_LIMIT:
                raise ValueError("Inline images exceed the 40 MB total limit; use provider-accessible URLs via env:NAME")
            url = f"data:{_mime(data[:12])};base64," + base64.b64encode(data).decode("ascii")
        inputs.append(ImageInput(record["role"], url))
    return tuple(inputs)


def _source_attempt(shot: dict[str, Any], attempt_id: str | None) -> dict[str, Any]:
    attempts = [a for a in shot.get("attempts", []) if a.get("result_path")]
    if attempt_id is not None:
        attempts = [a for a in attempts if a.get("attempt_id") == attempt_id]
    if len(attempts) > 1:
        raise ValueError("Multiple downloaded takes; choose one with --attempt")
    if not attempts:
        raise ValueError("The selected source shot/take has no downloaded result; run shot wait or download first")
    return attempts[0]


def extract_shot_frame(
    project: Path, shot: dict[str, Any], role: str, *, at: Decimal | None, attempt_id: str | None,
) -> dict[str, Any]:
    if at is not None and (not at.is_finite() or at < 0 or at > 86400):
        raise ValueError("--at must be a finite number of seconds between 0 and 86400")
    attempt = _source_attempt(shot, attempt_id)
    video = (project / attempt["result_path"]).resolve()
    if not video.is_file():
        raise FileNotFoundError(f"Downloaded source video is missing: {video}")
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise ValueError("Frame extraction requires FFmpeg on PATH; or attach an existing image instead")
    path = project / "assets" / "frames" / f"{uuid.uuid4().hex}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    # Input seek is accurate while transcoding. Tail mode overwrites the same
    # unique image with each decoded frame so the final write is the true tail.
    seek = ["-ss", str(at)] if at is not None else []
    cmd = [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *seek,
           "-protocol_whitelist", "file", "-i", str(video), "-map", "0:v:0",
           "-an", "-sn", "-dn", "-threads", "1"]
    cmd += ["-frames:v", "1"] if at is not None else ["-fps_mode", "passthrough"]
    cmd += ["-update", "1", str(path)]
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=180, check=False)
        if result.returncode or not path.is_file() or not path.stat().st_size:
            raise ValueError("Could not extract a frame; check the video and edit-out timestamp")
        record = image_record(project, role, str(path.resolve()))
    except BaseException as exc:
        path.unlink(missing_ok=True)
        if isinstance(exc, subprocess.TimeoutExpired):
            raise ValueError("FFmpeg timed out extracting a frame") from None
        raise
    record["from_shot"] = shot["id"]
    record["from_attempt"] = attempt["attempt_id"]
    if at is None:
        record["tail"] = True
    else:
        record["at_seconds"] = str(at)
    return record
