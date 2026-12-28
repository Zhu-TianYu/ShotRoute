from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from .media import extract_shot_frame, image_record, resolve_images
from .project import add_shot, create_project, load_project, replace_shot_media, save_project, utc_now
from .providers import alibaba, bytedance
from .providers.common.http import ProviderError, download_file
from .providers.common.media import FIRST_FRAME, IMAGE_ROLES, REFERENCE_IMAGE, input_mode
from .routing import route_shot
from .routing.router import _price, load_catalog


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
    prompt = add.add_mutually_exclusive_group(required=True)
    prompt.add_argument("--description", help="inline shot prompt")
    prompt.add_argument("--prompt-file", type=Path, help="UTF-8 file containing the exact shot prompt")
    add.add_argument("--duration", type=int)
    listing = commands.add_parser("list", help="list project shots")
    listing.add_argument("project", type=Path)
    show = commands.add_parser("show", help="show one shot record")
    show.add_argument("project", type=Path)
    show.add_argument("shot_id")
    media = commands.add_parser("media", help="replace or clear a shot's image inputs, optionally extracting a frame")
    media.add_argument("project", type=Path)
    media.add_argument("shot_id")
    media.add_argument("--first-frame", metavar="SOURCE", help="local image or env:NAME; fixes the opening frame")
    media.add_argument("--reference-image", metavar="SOURCE", action="append", default=[], help="local image or env:NAME; repeat in prompt order")
    media.add_argument("--from-shot", help="extract a frame from a downloaded take of another shot")
    media.add_argument("--attempt", help="source take ID, required when several takes are downloaded")
    frame = media.add_mutually_exclusive_group()
    frame.add_argument("--at", help="edit-out time in seconds in the downloaded shot")
    frame.add_argument("--tail", action="store_true", help="use the physical last frame of the untrimmed shot")
    media.add_argument("--frame-role", choices=IMAGE_ROLES, help="role of the extracted frame; defaults to first_frame")
    media.add_argument("--clear", action="store_true", help="remove attached image inputs without deleting files")
    route = commands.add_parser("route", help="estimate risk and recommend a model by cost")
    route.add_argument("project", type=Path)
    route.add_argument("shot_id")
    route.add_argument("--risk", choices=("auto", "low", "medium", "high"), default="auto")
    route.add_argument("--duration", type=int)
    route.add_argument("--resolution", default="720P")
    route.add_argument("--ratio", help="output ratio; defaults to adaptive for first_frame, otherwise 16:9")
    route.add_argument("--audio", choices=("any", "with", "silent"), default="any")
    route.add_argument("--currency", choices=("CNY", "USD"), default="CNY")
    route.add_argument("--fx-usd-to-cny", type=float)
    route.add_argument("--fx-cny-to-usd", type=float)

    submit = commands.add_parser("submit", help="submit one shot as a paid provider task")
    submit.add_argument("project", type=Path)
    submit.add_argument("shot_id")
    submit.add_argument("--provider", choices=("alibaba", "bytedance"))
    submit.add_argument("--model")
    submit.add_argument("--duration", type=int)
    submit.add_argument("--ratio")
    submit.add_argument("--resolution")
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

    models = sub.add_parser("models", help="list model IDs and available price evidence")
    models.add_argument("--provider", choices=("alibaba", "bytedance"))
    models.add_argument("--resolution", default="720P")
    sub.add_parser("provider-status", help="show credential and endpoint configuration")
    return parser


def _provider(name: str):
    return alibaba if name == "alibaba" else bytedance


def _get_shot(data: dict[str, Any], shot_id: str) -> dict[str, Any]:
    for shot in data["shots"]:
        if shot["id"] == shot_id:
            return shot
    raise KeyError(f"Unknown shot: {shot_id}")


def _shot_media(args: argparse.Namespace, data: dict[str, Any]) -> list[dict[str, Any]]:
    has_frames = args.at is not None or args.tail
    if (has_frames or args.attempt is not None or args.frame_role is not None) and args.from_shot is None:
        raise ValueError("--at, --tail, --attempt and --frame-role require --from-shot")
    if args.clear:
        if args.first_frame is not None or args.reference_image or args.from_shot is not None:
            raise ValueError("--clear cannot be combined with image inputs")
        return []
    records = []
    if args.first_frame is not None:
        records.append(image_record(args.project, FIRST_FRAME, args.first_frame))
    records.extend(image_record(args.project, REFERENCE_IMAGE, p) for p in args.reference_image)
    if args.from_shot is not None:
        if args.from_shot == args.shot_id or not has_frames:
            raise ValueError("Choose a different source shot and give --at SECONDS or --tail")
        try:
            seconds = Decimal(args.at) if args.at is not None else None
        except InvalidOperation:
            raise ValueError("--at must be a number of seconds") from None
        role = args.frame_role or FIRST_FRAME
        input_mode([record["role"] for record in records] + [role])
        source = _get_shot(data, args.from_shot)
        records.insert(0, extract_shot_frame(args.project, source, role, at=seconds, attempt_id=args.attempt))
    if not records:
        raise ValueError("Choose an image with --first-frame, --reference-image or --from-shot, or use --clear")
    return records


def _shot_ratio(ratio: str | None, roles: tuple[str, ...]) -> str:
    if FIRST_FRAME in roles:
        if ratio and ratio != "adaptive":
            raise ValueError("first_frame preserves the opening image aspect ratio; use --ratio adaptive")
        return "adaptive"
    return ratio or "16:9"


def _latest_attempt(shot: dict[str, Any]) -> dict[str, Any]:
    if not shot.get("attempts"):
        raise ValueError(f"Shot {shot['id']} has no generation attempts")
    return shot["attempts"][-1]


def _refresh(shot: dict[str, Any], attempt: dict[str, Any]) -> dict[str, Any]:
    result = _provider(attempt["provider"]).get_task(attempt["task_id"])
    if attempt.get("options", {}).get("media") and result.get("error_message"):
        # Providers can echo request content; do not save or print image URLs.
        result = {**result, "error_message": "Provider reported an image task error; check the provider console using the task ID."}
    attempt["status"] = result["status"]
    attempt["last_checked_at"] = utc_now()
    attempt["error_code"] = result.get("error_code")
    attempt["error_message"] = result.get("error_message")
    attempt["served_model"] = result.get("served_model")
    shot["status"] = result["status"]
    return result


def _download(path: Path, shot: dict[str, Any], attempt: dict[str, Any], url: str) -> Path:
    destination = path / "results" / shot["id"] / f"{attempt['attempt_id']}.mp4"
    actual = download_file(url, destination)
    attempt["result_path"] = str(actual.resolve())
    attempt["downloaded_at"] = utc_now()
    shot["result_path"] = str(actual.resolve())
    shot["status"] = "succeeded"
    return actual


def _save(path: Path, data: dict[str, Any]) -> None:
    save_project(path, data)


def main() -> int:
    args = _parser().parse_args()
    try:
        if args.command == "init":
            print(create_project(args.parent, args.name).resolve())
            return 0
        if args.command == "provider-status":
            alibaba_key = os.environ.get("SHOTROUTE_ALIBABA_API_KEY") or os.environ.get("DASHSCOPE_API_KEY")
            byteplus_key = os.environ.get("SHOTROUTE_BYTEDANCE_API_KEY") or os.environ.get("ARK_API_KEY")
            print(f"alibaba\tkey={'configured' if alibaba_key else 'not configured'}\tregion={os.environ.get('SHOTROUTE_ALIBABA_REGION', 'cn-beijing')}")
            print(f"  workspace={'configured' if os.environ.get('SHOTROUTE_ALIBABA_WORKSPACE_ID') else 'not configured'}")
            print(f"bytedance\tkey={'configured' if byteplus_key else 'not configured'}\tendpoint={os.environ.get('SHOTROUTE_BYTEDANCE_BASE_URL', 'https://ark.ap-southeast.bytepluses.com')}")
            return 0
        if args.command == "models":
            region = os.environ.get("SHOTROUTE_ALIBABA_REGION", "cn-beijing")
            for model in load_catalog()["models"]:
                if args.provider and model["provider"] != args.provider:
                    continue
                price = _price(model, region, args.resolution.upper())
                label = f"{price[1]:g} {price[0]}/sec" if price else "price unknown at selected resolution/region"
                print(f"{model['provider']}\t{model['family']}\t{model['model_id']}\t{label}\tquality={model.get('quality_evidence', 'unknown')}")
            return 0
        if args.command == "shot" and args.shot_command == "add":
            description = args.description
            if args.prompt_file is not None:
                description = args.prompt_file.read_bytes().decode("utf-8-sig")
                if not description.strip():
                    raise ValueError("--prompt-file must contain a nonempty prompt")
            print(json.dumps(add_shot(args.project, args.id, description, args.duration), ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command == "list":
            for shot in load_project(args.project)["shots"]:
                print(f'{shot["id"]}\t{shot["status"]}\t{shot["description"]}')
            return 0
        if args.command == "shot" and args.shot_command == "show":
            print(json.dumps(_get_shot(load_project(args.project), args.shot_id), ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command == "media":
            data = load_project(args.project)
            shot = _get_shot(data, args.shot_id)
            records = _shot_media(args, data)
            replace_shot_media(shot, records)
            _save(args.project, data)
            print(json.dumps({"shot_id": shot["id"], "input_mode": input_mode([m["role"] for m in records]), "media": records}, ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command == "route":
            data = load_project(args.project)
            shot = _get_shot(data, args.shot_id)
            duration = args.duration if args.duration is not None else (shot["requirements"].get("duration_seconds") or 5)
            roles = tuple(m["role"] for m in shot.get("media", []))
            ratio = _shot_ratio(args.ratio, roles)
            result = route_shot(
                shot["description"], risk=args.risk, duration=duration, resolution=args.resolution,
                currency=args.currency, usd_to_cny=args.fx_usd_to_cny, cny_to_usd=args.fx_cny_to_usd, audio_mode=args.audio, media_roles=roles, ratio=ratio,
            )
            selected = result.get("selected") or {}
            shot["routing"] = {
                **result, "provider": selected.get("provider"), "model": selected.get("model"),
                "duration_seconds": duration, "resolution": args.resolution.upper(),
                "ratio": ratio, "audio_mode": args.audio, "currency": args.currency,
            }
            _save(args.project, data)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command == "submit":
            data = load_project(args.project)
            shot = _get_shot(data, args.shot_id)
            routing = shot.get("routing") or {}
            media = shot.get("media", [])
            roles = tuple(m["role"] for m in media)
            if media and not (args.provider and args.model):
                raise ValueError("For image inputs, choose both --provider and --model after reviewing compatible candidates and pricing")
            provider_name = args.provider or routing.get("provider")
            model_name = args.model or routing.get("model")
            if not provider_name or not model_name:
                raise ValueError("Choose --provider and --model, or run shot route first")
            provider = _provider(provider_name)
            duration = args.duration if args.duration is not None else (routing.get("duration_seconds") or shot["requirements"].get("duration_seconds") or 5)
            ratio = _shot_ratio(args.ratio or routing.get("ratio"), roles)
            resolution = args.resolution or routing.get("resolution")
            audio_enabled = routing.get("audio_mode") != "silent" and not args.no_audio
            image_options = {}
            if media:
                provider.validate_image_roles(model_name, roles)
                image_options["images"] = resolve_images(args.project, media)
            response = provider.submit(model_name, shot["description"], duration=duration, ratio=ratio, resolution=resolution, audio=audio_enabled, **image_options)
            info = provider.get_info()
            attempt = {
                "attempt_id": uuid.uuid4().hex[:12], "provider": provider_name, "model": model_name,
                "api_version": info["api_version"], "region": info["region"], "endpoint": info["endpoint"],
                "status": response["status"], "task_id": response["task_id"], "request_id": response.get("request_id"),
                "submitted_at": utc_now(), "options": {"duration": duration, "ratio": ratio, "resolution": resolution, "audio": audio_enabled},
                "route_snapshot": {key: routing.get(key) for key in ("risk", "policy", "selected", "catalog_updated")},
            }
            if media:
                attempt["options"].update(input_mode=input_mode(roles), media=media)
            else:
                shot["routing"] = {**routing, "provider": provider_name, "model": model_name}
            shot["attempts"].append(attempt)
            shot["status"] = response["status"]
            _save(args.project, data)
            print(json.dumps(attempt, ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command in {"status", "download", "wait"}:
            if args.shot_command == "wait" and (args.interval < 5 or args.timeout < 1):
                raise ValueError("--interval must be at least 5 seconds and --timeout must be positive")
            data = load_project(args.project)
            shot = _get_shot(data, args.shot_id)
            attempt = _latest_attempt(shot)
            if args.shot_command == "wait":
                deadline = time.monotonic() + args.timeout
                while True:
                    result = _refresh(shot, attempt)
                    _save(args.project, data)
                    print(result["status"], flush=True)
                    if result.get("video_url"):
                        target = _download(args.project, shot, attempt, result["video_url"])
                        _save(args.project, data)
                        print(target.resolve())
                        return 0
                    if str(result["status"]).lower() in {"failed", "expired", "canceled", "cancelled"}:
                        raise ProviderError(f"Task ended with status {result['status']}: {result.get('error_code') or ''} {result.get('error_message') or ''}")
                    if time.monotonic() >= deadline:
                        print("Timed out waiting; task remains recorded and can be checked again.", file=sys.stderr)
                        return 3
                    time.sleep(args.interval)
            result = _refresh(shot, attempt)
            _save(args.project, data)
            if args.shot_command == "download":
                if not result.get("video_url"):
                    raise ValueError(f"Task is {result['status']}; no result URL is available yet")
                target = _download(args.project, shot, attempt, result["video_url"])
                _save(args.project, data)
                print(target.resolve())
            else:
                print(json.dumps({k: v for k, v in result.items() if k != "video_url"}, ensure_ascii=False, indent=2))
            return 0
    except (FileNotFoundError, FileExistsError, ValueError, KeyError, json.JSONDecodeError, ProviderError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
