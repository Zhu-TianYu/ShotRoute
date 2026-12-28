# ShotRoute

A local-first Codex Skill + CLI for planning AI video shots and routing each shot to a suitable provider/model. The MVP is shot-based; it does not assemble a finished film.

## Current state

This repository contains the local project and shot data foundation. Provider adapters are intentionally explicit per vendor. Model capability and quality claims must carry evidence and timestamps; no model is labeled “best” without evaluated data. API submission is not enabled until the exact official product, region, model IDs, and current request contracts are verified.

## Install for development

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
shotroute --help
```

## First workflow

```powershell
shotroute init "Rivalry short"
shotroute shot add .\rivalry-short --id shot-01 --description "Slow push-in; the character's expression gradually turns serious."
shotroute shot list .\rivalry-short
shotroute shot show .\rivalry-short shot-01
```

Each shot is an independent unit. Later provider commands will submit, inspect, retry, switch models, and download one shot at a time. Provider keys are read per vendor from environment variables; secrets are never stored in project files.

See [architecture](docs/architecture.md) and the [Codex Skill](skills/storyboard-video/SKILL.md).
