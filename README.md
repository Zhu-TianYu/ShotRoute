# ShotRoute

Local-first Codex Skills and CLI for planning AI video shots, estimating shot risk, routing to a cost-aware model candidate, and saving generated results.

**Chinese:** [README.zh-CN.md](README.zh-CN.md)

## MVP

- Plan and generate one shot at a time; full-film editing is out of scope.
- Codex Skills: `storyboard-video` and `shot-cost-router`.
- Providers: Alibaba Model Studio Wan/HappyWan and BytePlus ModelArk Seedance.
- Bring your own API keys. Routing makes a recommendation and never submits a paid task by itself.
- Text-to-video is supported. Reference image/video upload is a later increment.

## Setup

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
shotroute --help
```

Set provider variables in the current shell before generation. See [.env.example](.env.example); the CLI does not load `.env` automatically.

## Example

```powershell
shotroute init "Rivalry short"
shotroute shot add .\rivalry-short --id shot-01 --duration 5 --description "Slow push-in as one character's expression gradually turns serious."
shotroute models --provider alibaba
shotroute shot route .\rivalry-short shot-01 --risk medium --duration 5 --resolution 720P --currency CNY
shotroute shot submit .\rivalry-short shot-01
shotroute shot wait .\rivalry-short shot-01
```

For cross-currency comparison, pass a current conversion rate explicitly, for example `--fx-usd-to-cny 7.2` or `--fx-cny-to-usd 0.139`. Model prices are list-price estimates and vary with account region, model, resolution, and input mode. Quality evidence is listed separately; models without internal shot evaluations are marked not evaluated.

## Codex Skills

- [Storyboard Video](skills/storyboard-video/SKILL.md)
- [Shot Cost Router](skills/shot-cost-router/SKILL.md)
- [Release checklist](docs/release-checklist.md)

The importable Skill folders are under `skills/`. Run `scripts/install-codex-skills.ps1` to copy both Skills to the current user's Codex skill directory, or run `scripts/package-skills.ps1` to create `dist/shotroute-codex-skills.zip`. Restart or refresh Codex after installing.

## Checks and docs

- [Provider API contracts](docs/provider-api-contracts.md)
- Run the local test suite: `python -m unittest discover -s tests -v`
- Inspect provider configuration: `shotroute provider-status`
