from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from pathlib import Path
from typing import Any

from .project import add_shot, create_project, load_project, save_project, utc_now
from .providers.common.http import ProviderError, download_file
from .providers import alibaba, bytedance


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="shotroute", description="Plan and manage AI video shots")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="create a local shot project")
    init.add_argument("name")
    init.add_argument("--parent", type=Path, default=Path.cwd())

    shot = sub.add_parser("shot", help="manage individual shots")
    commands = shot.add_subparsers(dest="shot_command", required=True)
    add = commands.add_parser("add", help="record a shot brief")
    add.add_argument("project", type=Path)
    add.add_argument("--id", required=True)
    add.add_argument("--description", required=True)
    listing = commands.add_parser("list", help="list project shots")
    listing.add_argument("project", type=Path)
    show = commands.add_parser("show", help="show one shot record")
    show.add_argument("project", type=Path)
    show.add_argument("shot_id")

    submit = commands.add_parser("submit", help="submit one shot as a paid provider task")
    submit.add_argument("project", type=Path)
    submit.add_argument("shot_id")
    submit.add_argument("--provider", choices=("alibaba", "bytedance"), required=True)
    submit.add_argument("--model", required=True, help="exact model ID enabled for this account/region")
    submit.add_argument("--duration", type=int, default=5)
    submit.add_argument("--ratio", default="16:9")
    submit.add_argument("--resolution", help="optional; accepted values depend on provider/model")
    submit.add_argument("--no-audio", action="store_true")

    status = commands.add_parser("status", help="refresh provider state for the latest attempt")
    status.add_argument("project", type=Path)
    status.add_argument("shot_id")
    wait = commands.add_parser("wait", help="poll one shot and download it when ready")
    wait.add_argument("project", type=Path)
    wait.add_argument("shot_id")
    wait.add_argument("--interval", type=int, default=15)
    wait.add_argument("--timeout", type=int, default=1800)
    download = commands.add_parser("download", help="download the latest successful result")
    download.add_argument("project", type=Path)
    download.add_argument("shot_id")

    sub.add_parser("provider-status", help="show configured provider credentials and endpoint settings")
    return parser


def _provider(name: str):
    return alibaba if name == "alibaba" else bytedance


def _get_shot(data: dict[str, Any], shot_id: str) -> dict[str, Any]:
    for shot in data["shots"]:
        if shot["id"] == shot_id:
            return shot
    raise KeyError(f"Unknown shot: {shot_id}")


def _latest_attempt(shot: dict[str, Any]) -> dict[str, Any]:
    if not shot.get("attempts"):
        raise ValueError(f"Shot {shot['id']} has no generation attempts")
    return shot["attempts"][-1]


def _refresh(path: Path, shot: dict[str, Any], attempt: dict[str, Any]) -> dict[str, Any]:
    result = _provider(attempt["provider"]).get_task(attempt["task_id"])
    attempt["status"] = result["status"]
    attempt["last_checked_at"] = utc_now()
    attempt["error_code"] = result.get("error_code")
    attempt["error_message"] = result.get("error_message")
    attempt["served_model"] = result.get("served_model")
    shot["status"] = result["status"]
    attempt["_download_url"] = result.get("video_url")
    return result


def _persist_without_url(path: Path, data: dict[str, Any], attempt: dict[str, Any]) -> None:
    attempt.pop("_download_url", None)
    save_project(path, data)


def _download(path: Path, shot: dict[str, Any], attempt: dict[str, Any], url: str) -> Path:
    destination = path / "results" / shot["id"] / f"{attempt['attempt_id']}.mp4"
    actual = download_file(url, destination)
    attempt["result_path"] = str(actual.resolve())
    attempt["downloaded_at"] = utc_now()
    shot["result_path"] = str(actual.resolve())
    shot["status"] = "succeeded"
    return actual


def _update_from_provider(path: Path, shot_id: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    data = load_project(path)
    shot = _get_shot(data, shot_id)
    attempt = _latest_attempt(shot)
    result = _refresh(path, shot, attempt)
    return data, shot, result


def main() -> int:
    args = _parser().parse_args()
    try:
        if args.command == "init":
            path = create_project(args.parent, args.name)
            print(path.resolve())
            return 0
        if args.command == "provider-status":
            import os
            alibaba_key = os.environ.get("SHOTROUTE_ALIBABA_API_KEY") or os.environ.get("DASHSCOPE_API_KEY")
            byteplus_key = os.environ.get("SHOTROUTE_BYTEDANCE_API_KEY") or os.environ.get("ARK_API_KEY")
            print(f"alibaba\tkey={'configured' if alibaba_key else 'not configured'}\tregion={os.environ.get('SHOTROUTE_ALIBABA_REGION', 'cn-beijing')}")
            print(f"  workspace={'configured' if os.environ.get('SHOTROUTE_ALIBABA_WORKSPACE_ID') else 'not configured'}")
            print(f"bytedance\tkey={'configured' if byteplus_key else 'not configured'}\tendpoint={os.environ.get('SHOTROUTE_BYTEDANCE_BASE_URL', 'https://ark.ap-southeast.bytepluses.com')}")
            return 0
        if args.command == "shot" and args.shot_command == "add":
            shot = add_shot(args.project, args.id, args.description)
            print(json.dumps(shot, ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command == "list":
            for shot in load_project(args.project)["shots"]:
                print(f'{shot["id"]}\t{shot["status"]}\t{shot["description"]}')
            return 0
        if args.command == "shot" and args.shot_command == "show":
            print(json.dumps(_get_shot(load_project(args.project), args.shot_id), ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command == "submit":
            data = load_project(args.project)
            shot = _get_shot(data, args.shot_id)
            provider = _provider(args.provider)
            response = provider.submit(
                args.model,
                shot["description"],
                duration=args.duration,
                ratio=args.ratio,
                resolution=args.resolution,
                audio=not args.no_audio,
            )
            provider_info = provider.get_info()
            attempt = {
                "attempt_id": uuid.uuid4().hex[:12],
                "provider": args.provider,
                "model": args.model,
                "api_version": provider_info["api_version"],
                "region": provider_info["region"],
                "endpoint": provider_info["endpoint"],
                "status": response["status"],
                "task_id": response["task_id"],
                "request_id": response.get("request_id"),
                "submitted_at": utc_now(),
                "options": {"duration": args.duration, "ratio": args.ratio, "resolution": args.resolution, "audio": not args.no_audio},
            }
            shot["attempts"].append(attempt)
            shot["routing"] = {"provider": args.provider, "model": args.model, "evidence": []}
            shot["status"] = response["status"]
            save_project(args.project, data)
            print(json.dumps(attempt, ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command == "status":
            data, shot, result = _update_from_provider(args.project, args.shot_id)
            attempt = _latest_attempt(shot)
            _persist_without_url(args.project, data, attempt)
            print(json.dumps({k: v for k, v in result.items() if k != "video_url"} | {"shot_status": shot["status"]}, ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command == "download":
            data, shot, result = _update_from_provider(args.project, args.shot_id)
            attempt = _latest_attempt(shot)
            if not result.get("video_url"):
                _persist_without_url(args.project, data, attempt)
                raise ValueError(f"Task is {result['status']}; no result URL is available yet")
            target = _download(args.project, shot, attempt, result["video_url"])
            _persist_without_url(args.project, data, attempt)
            print(target.resolve())
            return 0
        if args.command == "shot" and args.shot_command == "wait":
            if args.interval < 5 or args.timeout < 1:
                raise ValueError("--interval must be at least 5 seconds and --timeout must be positive")
            data = load_project(args.project)
            shot = _get_shot(data, args.shot_id)
            attempt = _latest_attempt(shot)
            deadline = time.monotonic() + args.timeout
            while True:
                result = _refresh(args.project, shot, attempt)
                _persist_without_url(args.project, data, attempt)
                print(f"{result['status']}", flush=True)
                if result.get("video_url"):
                    target = _download(args.project, shot, attempt, result["video_url"])
                    _persist_without_url(args.project, data, attempt)
                    print(target.resolve())
                    return 0
                if str(result["status"]).lower() in {"failed", "expired", "canceled", "cancelled"}:
                    raise ProviderError(f"Task ended with status {result['status']}: {result.get('error_code') or ''} {result.get('error_message') or ''}")
                if time.monotonic() >= deadline:
                    print("Timed out waiting; task remains recorded and can be checked again.", file=sys.stderr)
                    return 3
                time.sleep(args.interval)
    except (FileNotFoundError, FileExistsError, ValueError, KeyError, json.JSONDecodeError, ProviderError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
