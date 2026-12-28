from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


class ProviderError(RuntimeError):
    pass


def request_json(
    url: str, *, method: str, headers: dict[str, str], body: dict[str, Any] | None = None,
    redact_media: bool = False,
) -> dict[str, Any]:
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            payload = response.read()
    except urllib.error.HTTPError as exc:
        if redact_media:
            raise ProviderError(f"HTTP {exc.code} from provider while submitting images") from None
        detail = exc.read().decode("utf-8", errors="replace")
        raise ProviderError(f"HTTP {exc.code} from provider: {detail[:2000]}") from exc
    except urllib.error.URLError as exc:
        raise ProviderError(f"Provider request failed: {exc.reason}") from exc
    try:
        result = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProviderError("Provider returned invalid JSON") from exc
    if not isinstance(result, dict):
        raise ProviderError("Provider returned an unexpected JSON shape")
    if result.get("code") and not result.get("output"):
        if redact_media:
            raise ProviderError("Provider rejected the image request")
        raise ProviderError(f"Provider error {result['code']}: {result.get('message', 'request failed')}")
    return result


def download_file(url: str, target: Path) -> Path:
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "ShotRoute/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=180) as response, temp.open("wb") as out:
            while chunk := response.read(1024 * 1024):
                out.write(chunk)
    except Exception:
        temp.unlink(missing_ok=True)
        raise
    if not temp.exists() or temp.stat().st_size == 0:
        temp.unlink(missing_ok=True)
        raise ProviderError("Downloaded result is empty")
    temp.replace(target)
    return target
