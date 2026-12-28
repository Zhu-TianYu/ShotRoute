from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_FILE = "project.json"


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")
    return slug or "video-project"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_project(path: Path) -> dict[str, Any]:
    file_path = path / PROJECT_FILE
    if not file_path.is_file():
        raise FileNotFoundError(f"No ShotRoute project at {file_path}")
    return json.loads(file_path.read_text(encoding="utf-8"))


def save_project(path: Path, data: dict[str, Any]) -> None:
    path.mkdir(parents=True, exist_ok=True)
    (path / PROJECT_FILE).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def create_project(parent: Path, name: str) -> Path:
    path = parent / slugify(name)
    if path.exists() and any(path.iterdir()):
        raise FileExistsError(f"Project directory is not empty: {path}")
    path.mkdir(parents=True, exist_ok=True)
    for child in ("shots", "assets", "results", "plans"):
        (path / child).mkdir(exist_ok=True)
    save_project(path, {
        "schema_version": 1,
        "name": name,
        "created_at": utc_now(),
        "shots": [],
    })
    return path


def replace_shot_media(shot: dict[str, Any], media: list[dict[str, Any]]) -> None:
    if media == shot.get("media", []):
        return
    if media:
        shot["media"] = media
    else:
        shot.pop("media", None)
    # A route for different input media must not authorize a text-only retry.
    shot["routing"] = {"provider": None, "model": None, "evidence": []}


def add_shot(path: Path, shot_id: str, description: str, duration_seconds: int | None = None) -> dict[str, Any]:
    data = load_project(path)
    if any(shot["id"] == shot_id for shot in data["shots"]):
        raise ValueError(f"Shot already exists: {shot_id}")
    shot = {
        "id": shot_id,
        "description": description,
        "status": "draft",
        "requirements": {
            "camera": None,
            "duration_seconds": duration_seconds,
            "subjects": [],
            "action": None,
            "composition": None,
            "continuity": [],
            "audio": "unknown",
        },
        "routing": {"provider": None, "model": None, "evidence": []},
        "attempts": [],
        "result_path": None,
        "created_at": utc_now(),
    }
    data["shots"].append(shot)
    save_project(path, data)
    return shot
