from __future__ import annotations

import os
from typing import Any
from urllib.parse import quote

from ..common.http import ProviderError, request_json

WAN27_PREFIX = "wan2.7-t2v"
WAN3_MODELS = {"wan3.0-video", "wan3.0-video-prime"}
HAPPYWAN_MODELS = {"happywan", "happywan-prime", "happywan-prime-us"}
LEGACY_T2V_MODELS = {
    "wan2.6-t2v", "wan2.5-t2v-preview", "wan2.2-t2v-plus",
    "wanx2.1-t2v-turbo", "wanx2.1-t2v-plus",
}


def get_info() -> dict[str, str]:
    region = os.environ.get("SHOTROUTE_ALIBABA_REGION", "cn-beijing")
    workspace = os.environ.get("SHOTROUTE_ALIBABA_WORKSPACE_ID", "<workspace-id>")
    return {"api_version": "dashscope-http-v1", "region": region, "endpoint": f"https://{workspace}.{region}.maas.aliyuncs.com"}


def _config() -> tuple[str, str]:
    key = os.environ.get("SHOTROUTE_ALIBABA_API_KEY") or os.environ.get("DASHSCOPE_API_KEY")
    workspace = os.environ.get("SHOTROUTE_ALIBABA_WORKSPACE_ID")
    if not key:
        raise ProviderError("Set SHOTROUTE_ALIBABA_API_KEY (or DASHSCOPE_API_KEY).")
    if not workspace:
        raise ProviderError("Set SHOTROUTE_ALIBABA_WORKSPACE_ID; the selected API uses a workspace endpoint.")
    region = os.environ.get("SHOTROUTE_ALIBABA_REGION", "cn-beijing")
    allowed = {"cn-beijing", "ap-southeast-1", "ap-northeast-1", "eu-central-1", "us-east-1", "cn-hongkong"}
    if region not in allowed:
        raise ProviderError(f"Unsupported documented Alibaba region: {region}")
    return key, f"https://{workspace}.{region}.maas.aliyuncs.com"


def _legacy_size(ratio: str, resolution: str | None) -> str | None:
    if ratio == "adaptive" and not resolution:
        return None
    tier = (resolution or "720P").upper()
    sizes = {
        "480P": {"16:9": "832*480", "9:16": "480*832", "1:1": "624*624"},
        "720P": {"16:9": "1280*720", "9:16": "720*1280", "1:1": "960*960", "4:3": "1088*832", "3:4": "832*1088"},
        "1080P": {"16:9": "1920*1080", "9:16": "1080*1920", "1:1": "1440*1440", "4:3": "1632*1248", "3:4": "1248*1632"},
    }
    if tier not in sizes:
        raise ProviderError("Legacy Wan resolution must be 480P, 720P, or 1080P.")
    if ratio == "adaptive":
        ratio = "16:9"
    if ratio not in sizes[tier]:
        raise ProviderError(f"Ratio {ratio} is not supported at {tier} for legacy Wan text-to-video.")
    return sizes[tier][ratio]


def _body(model: str, prompt: str, *, duration: int, ratio: str, resolution: str | None, audio: bool) -> dict[str, Any]:
    name = model.lower()
    parameters: dict[str, Any]
    if name.startswith(WAN27_PREFIX):
        if not 2 <= duration <= 15:
            raise ProviderError("Wan 2.7 T2V duration must be 2-15 seconds.")
        if not audio:
            raise ProviderError("Wan 2.7 T2V generates audio; silent output is not exposed by this adapter.")
        resolution = (resolution or "1080P").upper()
        if resolution not in {"720P", "1080P"}:
            raise ProviderError("Wan 2.7 T2V resolution must be 720P or 1080P.")
        if ratio not in {"16:9", "9:16", "1:1", "4:3", "3:4"}:
            raise ProviderError("Wan 2.7 T2V ratio must be 16:9, 9:16, 1:1, 4:3, or 3:4.")
        parameters = {"duration": duration, "ratio": ratio, "resolution": resolution, "prompt_extend": True}
    elif name in WAN3_MODELS:
        if duration != -1 and not 2 <= duration <= 30:
            raise ProviderError("Wan 3.0 duration must be 2-30 seconds or -1.")
        parameters = {"duration": duration, "ratio": ratio, "audio": audio, "prompt_extend": True}
        if resolution:
            resolution = resolution.upper()
            if resolution not in {"480P", "720P", "1080P"}:
                raise ProviderError("Wan 3.0 resolution must be 480P, 720P, or 1080P.")
            parameters["resolution"] = resolution
    elif name in HAPPYWAN_MODELS:
        if duration != -1 and not 2 <= duration <= 45:
            raise ProviderError("HappyWan duration must be 2-45 seconds or -1.")
        parameters = {"duration": duration, "ratio": ratio, "audio": audio, "reference_task_type": "auto"}
        if resolution:
            resolution = resolution.upper()
            valid = {"480P", "720P", "1080P", "4K"} if name in {"happywan-prime", "happywan-prime-us"} else {"480P", "720P", "1080P"}
            if resolution not in valid:
                raise ProviderError(f"{model} resolution must be one of {', '.join(sorted(valid))}.")
            parameters["resolution"] = resolution
    elif name in LEGACY_T2V_MODELS:
        if name == "wan2.6-t2v" and duration != -1 and not 2 <= duration <= 15:
            raise ProviderError("wan2.6-t2v duration must be 2-15 seconds or -1.")
        if name == "wan2.5-t2v-preview" and duration not in {5, 10}:
            raise ProviderError("wan2.5-t2v-preview duration must be 5 or 10 seconds.")
        if name in {"wan2.2-t2v-plus", "wanx2.1-t2v-turbo", "wanx2.1-t2v-plus"} and duration != 5:
            raise ProviderError(f"{model} has a fixed 5-second duration.")
        parameters = {"prompt_extend": True}
        size = _legacy_size(ratio, resolution)
        if size:
            parameters["size"] = size
        if name == "wan2.6-t2v":
            parameters["duration"] = duration
            parameters["shot_type"] = "single"
            parameters["audio"] = audio
        elif name == "wan2.5-t2v-preview" and not audio:
            raise ProviderError("wan2.5-t2v-preview does not expose a silent-output switch in this adapter.")
    else:
        raise ProviderError(
            f"Unsupported Alibaba text-to-video model ID: {model}. Supported adapters: Wan 3.0, legacy Wan T2V, HappyWan."
        )
    return {"model": model, "input": {"prompt": prompt}, "parameters": parameters}


def submit(model: str, prompt: str, *, duration: int, ratio: str, resolution: str | None, audio: bool) -> dict[str, Any]:
    key, base = _config()
    result = request_json(
        f"{base}/api/v1/services/aigc/video-generation/video-synthesis",
        method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "X-DashScope-Async": "enable"},
        body=_body(model, prompt, duration=duration, ratio=ratio, resolution=resolution, audio=audio),
    )
    output = result.get("output") or {}
    task_id = output.get("task_id")
    if not task_id:
        raise ProviderError(f"Alibaba response did not include output.task_id: {result}")
    return {"task_id": task_id, "status": output.get("task_status", "PENDING"), "request_id": result.get("request_id")}


def get_task(task_id: str) -> dict[str, Any]:
    key, base = _config()
    result = request_json(
        f"{base}/api/v1/tasks/{quote(task_id, safe='')}",
        method="GET",
        headers={"Authorization": f"Bearer {key}"},
    )
    output = result.get("output") or {}
    return {
        "task_id": output.get("task_id", task_id),
        "status": output.get("task_status", "UNKNOWN"),
        "video_url": output.get("video_url"),
        "error_code": output.get("code"),
        "error_message": output.get("message"),
        "request_id": result.get("request_id"),
        "served_model": (output.get("usage") or {}).get("served_model"),
    }
