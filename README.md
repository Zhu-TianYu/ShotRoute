# ShotRoute

[简体中文](README.zh.md)

**Plan AI video one shot at a time, estimate the cost before submitting, and keep each generation attempt traceable.** ShotRoute combines two Codex Skills with a local Python CLI. Start from a creative brief, turn it into editable shot records, then decide which shots to generate with your own provider account.

## What problem does ShotRoute solve?

- **A brief is not yet a generation plan.** Break it into shots with a primary action, camera direction, duration, continuity notes, and audio requirements.
- **Difficult shots can get expensive to retry.** Assess generation risk before spending: start with a compatible budget candidate for simple shots, try a short sample for medium-risk shots, and split difficult actions before testing them.
- **A lower price is not better quality.** Compare documented single-attempt prices without confusing them with model quality or assuming a model excels at a particular style.
- **Retries are hard to track across providers.** Keep recommendations, generation attempts, task IDs, and local result paths together in `project.json`.

## What the Skills do

| Skill | Input | Output |
| --- | --- | --- |
| [`storyboard-video`](skills/storyboard-video/SKILL.md) | A creative brief: runtime, aspect ratio, style, dialogue or sound, and continuity constraints | An editable shot plan with purpose, subject, action, framing, camera movement, duration, continuity, and audio requirements. The Skill creates local shot records and hands each shot to the router. |
| [`shot-cost-router`](skills/shot-cost-router/SKILL.md) | A shot description and its generation constraints | A low/medium/high risk assessment, a compatible model recommendation when a known price is available, a one-attempt estimate, price evidence, and a suggested test strategy. It does not submit a task. |

Use the first Skill for a new sequence or the second on its own to evaluate a shot you already have. The CLI also works without Codex.

## Installation

### 1. Install the CLI

You need Git and Python 3.11 or newer. These examples use PowerShell and assume you run subsequent commands in the activated shell:

```powershell
git clone https://github.com/Zhu-TianYu/ShotRoute.git
cd ShotRoute
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
shotroute --help
```

On macOS or Linux, after cloning and entering the repository, use `python3 -m venv .venv` and `source .venv/bin/activate`, then run `python -m pip install -e .`.

### 2. Install the Codex Skills (optional for CLI-only use)

On Windows, run this from the repository root:

```powershell
.\scripts\install-codex-skills.ps1
```

The script copies both folders to `%USERPROFILE%\.agents\skills`. On macOS or Linux, copy them yourself:

```bash
mkdir -p "$HOME/.agents/skills"
cp -R skills/storyboard-video skills/shot-cost-router "$HOME/.agents/skills/"
```

With the CLI available in Codex's shell, start a new session after installation. To package only the Skills for distribution, run `./scripts/package-skills.ps1` in PowerShell; it creates `dist/shotroute-codex-skills.zip`. The ZIP does not install the CLI.

## Quick start: plan and route without an API key

### In Codex

```text
Use $storyboard-video and $shot-cost-router to plan a 15-second, 16:9 scene:
a traveler waits at a bus stop, notices the last bus approaching, and stands up.
Make a local shot plan with shot IDs, durations, camera and continuity notes.
Show the risk, suggested model, and one-attempt cost for each shot if available.
Stop at planning and routing; do not submit any generation tasks.
```

### From the terminal

Run this once in a directory that does not already contain a nonempty `bus-stop-demo` project:

```powershell
shotroute init "Bus stop demo"
shotroute shot add ./bus-stop-demo --id shot-01 --duration 5 --description "Slow push-in as one traveler notices a light offscreen, then looks up."
shotroute shot route ./bus-stop-demo shot-01 --risk medium --duration 5 --resolution 720P --ratio 16:9 --audio any --currency CNY
shotroute shot show ./bus-stop-demo shot-01
```

`init` prints the directory it creates. Use that path for later commands; a name with no ASCII letters or digits currently falls back to `video-project`. The route is saved to `bus-stop-demo/project.json`. It contains the recommended candidate if one is available, cost and evidence, and a risk-based test policy. `shotroute models` shows catalog IDs and prices, not the models enabled on your account.

## Generate a shot (optional, may incur charges)

The current CLI has adapters for Alibaba Cloud Model Studio (Wan/HappyWan) and BytePlus ModelArk (Seedance). After reviewing the route and checking that the exact model is enabled for your account and region, set your own provider variables in the current shell. The CLI does not automatically load `.env`.

| Adapter | Environment variables |
| --- | --- |
| Alibaba (`alibaba`) | `SHOTROUTE_ALIBABA_API_KEY`, `SHOTROUTE_ALIBABA_WORKSPACE_ID`, `SHOTROUTE_ALIBABA_REGION` |
| BytePlus (`bytedance`) | `SHOTROUTE_BYTEDANCE_API_KEY`, `SHOTROUTE_BYTEDANCE_BASE_URL` |

See [`.env.example`](.env.example) for variable names and defaults and the [provider contracts](docs/provider-api-contracts.md) for endpoint details. Check the shell configuration with `shotroute provider-status`; it does not verify that an account can submit to a particular model.

```powershell
shotroute provider-status
shotroute shot submit ./bus-stop-demo shot-01
shotroute shot wait ./bus-stop-demo shot-01
```

`submit` sends a paid provider request; it is separate from `route`. `wait` polls the latest attempt and downloads the MP4 to `results/<shot-id>/<attempt-id>.mp4` inside the project. If waiting times out, use `shot status` or `shot wait` again rather than resubmitting. A new submission creates a separate attempt.

For a CNY/USD comparison, supply a current rate with `--fx-usd-to-cny` or `--fx-cny-to-usd`, or use the matching environment variable in [`.env.example`](.env.example). Without a rate, candidates in the other currency are not ranked. Estimates use dated list prices for one attempt, not a billing quote; they exclude retries, discounts, and input-media fees.

## Design and repository structure

```text
Creative brief → storyboard-video → editable shot records
               → shot-cost-router + local model catalog → saved recommendation
               → explicit submission → provider task → polling → local MP4
```

| Path | Responsibility |
| --- | --- |
| [`skills/`](skills/) | Source for the two distributable Codex Skills |
| [`src/shotroute/cli.py`](src/shotroute/cli.py) and [`project.py`](src/shotroute/project.py) | CLI entry points, local project records, and the attempt workflow |
| [`src/shotroute/routing/`](src/shotroute/routing/) and [`model_catalog.json`](src/shotroute/model_catalog.json) | Risk heuristics, compatibility and cost ranking, and dated capability/price/quality records |
| [`src/shotroute/providers/`](src/shotroute/providers/) | Vendor-specific requests and response normalization |
| [`scripts/`](scripts/), [`tests/`](tests/), [`docs/`](docs/) | Skill install/package scripts, local tests, and implementation notes |

See the [architecture notes](docs/architecture.md) and [release checklist](docs/release-checklist.md) for design decisions and acceptance checks.

## Contributing

- **Report a real shot:** use a title such as `[Shot feedback] slow push-in / model ID / 5s`. Include the prompt or a sanitized brief; risk, duration, aspect ratio, resolution, and audio mode; model ID and region; expected vs. actual result; and a timestamp or shareable sample if helpful. Label whether the result comes from offline routing, a mocked test, or a real provider run.
- **Change the workflow:** describe the smallest behavior change and how to reproduce it. Follow [AGENTS.md](AGENTS.md), add a local regression test when behavior changes, and keep both READMEs and the affected Skill or provider docs in sync. Run `python -m unittest discover -s tests -v`; the default suite uses no live credentials or paid requests.
- **Share only material you can publish:** remove API keys, signed result URLs, private briefs, and unapproved client assets before filing an issue or opening a pull request.

## Boundaries

- The current generation workflow is local and shot-by-shot, and the provider adapters support **text-to-video**. There is no reference image/video upload, web UI, timeline editing, or full-film export in this MVP.
- The recommender chooses the lowest known estimated cost among eligible catalog candidates. Risk changes the suggested validation strategy, not the price ranking. The catalog does not establish visual quality or style superiority; unevaluated models are marked `not_evaluated`.
- The CLI does not check live account entitlements. Region, model ID, input limits, billing, and output behavior need account-specific verification. Local tests are not live provider acceptance.

## License

This repository does not currently contain a `LICENSE` file or declare an open-source license. Do not assume the terms of another project apply; contact the maintainers before reuse, redistribution, or incorporation into other work.
