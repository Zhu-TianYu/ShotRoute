from __future__ import annotations

import os
from typing import Any
from urllib.parse import quote

from ..common.http import ProviderError, request_json


def get_info() -> dict[str, str]:
    base = os.environ.get("SHOTROUTE_BYTEDANCE_BASE_URL", "https://ark.ap-southeast.bytepluses.com").rstrip("/")
    return {"api_version": "v3", "region": "configured-endpoint", "endpoint": base}


def _config() -> tuple[str, str]:
    key = os.environ.get("SHOTROUTE_BYTEDANCE_API_KEY") or os.environ.get("ARK_API_KEY")
    if not key:
        raise ProviderError("Set SHOTROUTE_BYTEDANCE_API_KEY (or ARK_API_KEY).")
    base = os.environ.get("SHOTROUTE_BYTEDANCE_BASE_URL", "https://ark.ap-southeast.bytepluses.com").rstrip("/")
    return key, base


def submit(model: str, prompt: str, *, duration: int, ratio: str, resolution: str | None, audio: bool) -> dict[str, Any]:
    key, base = _config()
    normalized = model.lower()
    if ("2.5" in normalized or "2.6" in normalized) and duration != -1 and not 4 <= duration <= 30:
        raise ProviderError("Seedance 2.5/2.6 duration must be 4-30 seconds or -1.")
    if "2.0" in normalized and duration != -1 and not 4 <= duration <= 15:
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
    result = request_json(
        f"{base}/api/v3/contents/generations/tasks",
        method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        body=body,
    )
    task_id = result.get("id")
    if not task_id:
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
