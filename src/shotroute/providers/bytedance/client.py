from __future__ import annotations

import os
import re
from typing import Any
from urllib.parse import quote

from ..common.http import ProviderError, request_json
from ..common.media import FIRST_FRAME, REFERENCE_IMAGE, ImageInput, validate_image_sources, validate_media


def _family(model: str) -> tuple[str, bool] | None:
    match = re.search(r"(?:^|-)seedance-2[.-]([056])(?:-(flash|fast))?(?:-[0-9]+)?$", model.lower())
    return (match[1], match[2] is not None) if match else None


def validate_image_roles(model: str, roles: tuple[str, ...]) -> None:
    if not roles:
        return
    family = _family(model)
    if family is None:
        raise ProviderError(f"{model} is not a supported explicit Seedance 2.0/2.5/2.6 model ID for images")
    version, flash = family
    limit = 9 if version == "0" else (10 if flash else 30)
    validate_media(model, roles, max_references=limit)


def get_info() -> dict[str, str]:
    base = os.environ.get("SHOTROUTE_BYTEDANCE_BASE_URL", "https://ark.ap-southeast.bytepluses.com").rstrip("/")
    return {"api_version": "v3", "region": "configured-endpoint", "endpoint": base}


def _config() -> tuple[str, str]:
    key = os.environ.get("SHOTROUTE_BYTEDANCE_API_KEY") or os.environ.get("ARK_API_KEY")
    if not key:
        raise ProviderError("Set SHOTROUTE_BYTEDANCE_API_KEY (or ARK_API_KEY).")
    base = os.environ.get("SHOTROUTE_BYTEDANCE_BASE_URL", "https://ark.ap-southeast.bytepluses.com").rstrip("/")
    return key, base


def submit(
    model: str, prompt: str, *, duration: int, ratio: str, resolution: str | None, audio: bool,
    images: tuple[ImageInput, ...] = (),
) -> dict[str, Any]:
    roles = tuple(image.role for image in images)
    validate_image_roles(model, roles)
    validate_image_sources(images, extra_schemes=("asset",))
    if FIRST_FRAME in roles and ratio != "adaptive":
        raise ProviderError("Seedance first_frame requires --ratio adaptive")
    family = _family(model)
    version = family[0] if family else None
    if images and resolution and family:
        allowed = {
            ("0", False): {"480p", "720p", "1080p", "4k"}, ("0", True): {"480p", "720p"},
            ("5", False): {"480p", "720p", "1080p", "4k"}, ("5", True): {"480p", "720p"},
            ("6", False): {"720p", "1080p", "4k"}, ("6", True): {"480p", "720p", "1080p"},
        }
        if resolution.lower() not in allowed[family]:
            raise ProviderError(f"{model} image mode does not support resolution {resolution}")
    normalized = model.lower()
    if (version in {"5", "6"} or "2.5" in normalized or "2.6" in normalized) and duration != -1 and not 4 <= duration <= 30:
        raise ProviderError("Seedance 2.5/2.6 duration must be 4-30 seconds or -1.")
    if (version == "0" or "2.0" in normalized) and duration != -1 and not 4 <= duration <= 15:
        raise ProviderError("Seedance 2.0 duration must be 4-15 seconds or -1.")
    if duration != -1 and duration < 1:
        raise ProviderError("Seedance duration must be positive or -1.")
    body: dict[str, Any] = {
        "model": model,
        "content": [{"type": "text", "text": prompt}],
        "duration": duration,
        "ratio": ratio,
        "generate_audio": audio,
    }
    if resolution:
        body["resolution"] = resolution.lower()
    if images:
        body["content"].extend({"type": "image_url", "image_url": {"url": image.url}, "role": image.role} for image in images)
        if REFERENCE_IMAGE in roles and version in {"5", "6"}:
            body["omni_reference_task_type"] = "reference"
    key, base = _config()
    result = request_json(
        f"{base}/api/v3/contents/generations/tasks",
        method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        body=body, **({"redact_media": True} if images else {}),
    )
    task_id = result.get("id")
    if not task_id:
        if images:
            raise ProviderError("BytePlus image response did not include id")
        raise ProviderError(f"BytePlus response did not include id: {result}")
    return {"task_id": task_id, "status": result.get("status", "queued"), "request_id": result.get("request_id")}


def get_task(task_id: str) -> dict[str, Any]:
    key, base = _config()
    result = request_json(
        f"{base}/api/v3/contents/generations/tasks/{quote(task_id, safe='')}",
        method="GET",
        headers={"Authorization": f"Bearer {key}"},
    )
    content = result.get("content") or {}
    error = result.get("error") or {}
    if not isinstance(error, dict):
        error = {"message": str(error)} if error else {}
    return {
        "task_id": result.get("id", task_id),
        "status": result.get("status", "unknown"),
        "video_url": content.get("video_url"),
        "error_code": error.get("code"),
        "error_message": error.get("message"),
        "request_id": result.get("request_id"),
        "served_model": result.get("model"),
    }
