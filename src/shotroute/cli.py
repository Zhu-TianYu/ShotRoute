from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .project import add_shot, create_project, load_project


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="shotroute", description="Plan and manage AI video shots")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="create a local shot project")
    init.add_argument("name")
    init.add_argument("--parent", type=Path, default=Path.cwd())

    shot = sub.add_parser("shot", help="manage individual shots")
    shot_sub = shot.add_subparsers(dest="shot_command", required=True)
    add = shot_sub.add_parser("add", help="record a shot brief")
    add.add_argument("project", type=Path)
    add.add_argument("--id", required=True)
    add.add_argument("--description", required=True)
    listing = shot_sub.add_parser("list", help="list project shots")
    listing.add_argument("project", type=Path)
    show = shot_sub.add_parser("show", help="show one shot record")
    show.add_argument("project", type=Path)
    show.add_argument("shot_id")

    sub.add_parser("provider-status", help="show configured provider credentials")
    return parser


def main() -> int:
    args = _parser().parse_args()
    try:
        if args.command == "init":
            path = create_project(args.parent, args.name)
            print(path.resolve())
            return 0
        if args.command == "shot" and args.shot_command == "add":
            shot = add_shot(args.project, args.id, args.description)
            print(json.dumps(shot, ensure_ascii=False, indent=2))
            return 0
        if args.command == "shot" and args.shot_command == "list":
            project = load_project(args.project)
            for shot in project["shots"]:
                print(f'{shot["id"]}\t{shot["status"]}\t{shot["description"]}')
            return 0
        if args.command == "shot" and args.shot_command == "show":
            project = load_project(args.project)
            for shot in project["shots"]:
                if shot["id"] == args.shot_id:
                    print(json.dumps(shot, ensure_ascii=False, indent=2))
                    return 0
            raise KeyError(f"Unknown shot: {args.shot_id}")
        if args.command == "provider-status":
            import os
            for label, env_name in (
                ("bytedance", "SHOTROUTE_BYTEDANCE_API_KEY"),
                ("alibaba", "SHOTROUTE_ALIBABA_API_KEY"),
            ):
                print(f"{label}\t{'configured' if os.environ.get(env_name) else 'not configured'}")
            print("Live provider adapters are not enabled yet.")
            return 0
    except (FileNotFoundError, FileExistsError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
