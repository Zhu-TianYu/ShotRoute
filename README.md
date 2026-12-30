# ShotRoute

[简体中文](README.zh.md)

**Plan AI video one shot at a time, estimate the cost before submitting, and keep each generation attempt traceable.** ShotRoute combines one Agent Skill with a local Python CLI. Start from a creative brief, turn it into editable shot records, then decide which shots to generate with your own provider account.

## What problem does ShotRoute solve?

- **A brief is not yet a generation plan.** Break it into shots with a primary action, camera direction, duration, continuity notes, and audio requirements.
- **Difficult shots can get expensive to retry.** Assess generation risk before spending: start with a compatible budget candidate for simple shots, try a short sample for medium-risk shots, and split difficult actions before testing them.
- **A lower price is not better quality.** Compare documented single-attempt prices without confusing them with model quality or assuming a model excels at a particular style.
- **Retries are hard to track across providers.** Keep recommendations, generation attempts, task IDs, and local result paths together in `project.json`.

## One Skill, two ways to start

Call the [ShotRoute Skill](skills/shotroute/SKILL.md) once: `$shotroute` in Codex or `/shotroute` in Claude Code. It reads only the references needed for the request:

| If you have… | ShotRoute delivers… |
| --- | --- |
| A story, script, or rough idea | Reusable reference-image prompts, an editable shot plan, and individually copyable video prompts, written with the [SEALCaM-based shot guide](skills/shotroute/references/storyboard-video.md). It can recommend a model and estimate cost next to each prompt. |
| A finished prompt or a numbered shot list | A [risk and cost recommendation](skills/shotroute/references/shot-cost-router.md) for each shot. Finished prompts keep their original wording and boundaries unless you ask for edits; missing prompts can be written for shot briefs. |

When a plan needs recurring visuals, start with a reusable asset list and copy-ready image prompts for references that still need to be made. The video plan then uses one three-column table: shot, copy-ready prompt, and risk difficulty. The shot column lists attachments in order. Each video prompt gives the opening state, visible beats, any timed in-clip cut, and the closing state. Prompts include dialogue and relevant generated sound by default, with no subtitles or on-screen text in the picture. Each risk cell states the level and the concrete reason.

For independently generated clips, use ordinary reference images for shared characters, locations, and props. The outgoing prompt and the next opening prompt describe matching action or visual states so the clips can be cut together without supplying first or last frames. Use a selected edit-out as a locked first frame when the workflow calls for exact-image continuation. The [continuity and reference handoff](skills/shotroute/references/storyboard-video.md#plan-cuts-and-picture-references) keeps between-clip edits separate from cuts rendered inside a clip. [Provider input mappings](docs/provider-api-contracts.md#picture-inputs-for-manual-handoff--手动交接的图片输入) apply to manual and CLI handoff.

## Install by asking your agent

Open **Codex or Claude Code** in the project where you want to use ShotRoute. Copy the paragraph below into chat. The agent handles the platform-specific steps; you don't need to run an installer script.

```text
Install ShotRoute for this project. Use the local ShotRoute checkout if it already exists; otherwise get the source from https://github.com/Zhu-TianYu/ShotRoute. Copy the entire skills/shotroute folder, including SKILL.md and references/, plus the repository LICENSE into the installed Skill folder. Use .agents/skills/shotroute for Codex or .claude/skills/shotroute for Claude Code, relative to this project root. Preserve existing custom files and leave global settings alone. If Python 3.11+ is available, install the CLI from that source into an isolated .venv-shotroute environment in this project and verify that shotroute --help and shotroute models work from it. If the CLI can't be installed, finish the Skill setup and tell me what is missing. Verify the installed files and report the Skill path, the CLI path if available, and how to invoke the Skill. Do not ask for API keys or submit generation tasks.
```

Then use `$shotroute` in Codex or `/shotroute` in Claude Code. The Skill can write prompts without the CLI; local model recommendations and estimates need the CLI or local catalog, and CLI submission needs the CLI. If the new Skill isn't listed, start a fresh session in the same project.

## Quick start: plan and route without an API key

### In Codex or Claude Code

For Claude Code, replace `$shotroute` with `/shotroute` in the examples below.

```text
Use $shotroute to plan a 15-second, 16:9 scene: a traveler at a bus stop
notices the last bus approaching and stands up. Give me each shot's copy-ready
prompt, risk, suggested model, and one-attempt estimate. Do not submit.
```

If you already have a prompt:

```text
Use $shotroute to recommend a model for this 5-second 720P, 16:9 silent shot:
"Locked-off close-up of rain rippling through a streetlight reflection."
Keep my prompt unchanged and show it with the recommendation. Do not submit.
```

### From the terminal (CLI only)

Use the CLI path reported by the installer agent or activate the project virtual environment first. Run this once in a directory that does not already contain a nonempty `bus-stop-demo` project:

```powershell
shotroute init "Bus stop demo"
shotroute shot add ./bus-stop-demo --id shot-01 --duration 5 --description "Slow push-in as one traveler notices a light offscreen, then looks up."
shotroute shot route ./bus-stop-demo shot-01 --risk medium --duration 5 --resolution 720P --ratio 16:9 --audio any --currency CNY
shotroute shot show ./bus-stop-demo shot-01
```

For a full or multiline prompt, use `shotroute shot add ./bus-stop-demo --id shot-02 --duration 5 --prompt-file ./shot-02.txt` with an existing UTF-8 text file. The CLI saves its text as the shot description and submits that same prompt. On a Windows terminal with a legacy encoding, set `$env:PYTHONUTF8 = "1"` if multilingual output is garbled or errors.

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

## Continue or cut between shots with images

Add the source and destination shots first. For a continuation, download the selected source take with `shot wait` or `shot download`. If `s01` has several downloaded takes, also pass `--attempt <take-id>`; check IDs with `shot show`. For a cut, attach reusable images without fixing the opening composition.

```bash
# Same-image continuation: s01 is downloaded, and the edit ends at 2.8s.
shotroute shot media ./demo s02 --from-shot s01 --at 2.8

# Cut to a different composition: keep the scene and character as references.
shotroute shot media ./demo s03 --reference-image assets/scene.png --reference-image assets/character.png

shotroute shot show ./demo s03
shotroute shot route ./demo s03
# Optional paid generation after reviewing model, image inputs, and cost.
shotroute shot submit ./demo s03 --provider alibaba --model wan3.0-video
```

- Extracting a frame requires **FFmpeg on PATH**. Use `--at` for the actual edit boundary; use `--tail` only when the cut is at the physical end of the clip. To use a frame from `s01` **as a reference on a cut**, add `--frame-role reference_image` to the extraction command. A first-frame input uses `adaptive`; a reference-only shot can use a separate output ratio.
- `shot media` replaces the shot's ordered inputs and clears stale routing. `--clear` removes inputs without deleting their files or changing older attempts. Relative image paths are resolved from the project folder. Attach local PNG, JPEG, or WebP images (up to 10 MB per image and 40 MB total for CLI inline inputs, subject to provider limits), or use `env:NAME` for a provider-accessible URL or supported asset URI. Only the environment variable name is stored. For prompt references such as `Image 1` or `图1`, match the reference-image order shown by `shot show`.
- Image routing is local and compares verified image-mode estimates when available; unmatched modes, regions or examples remain unpriced. Image submission requires **both** `--provider` and `--model`. The adapter validates image roles before creating a task; the exact account, supported input details, and price still need review. Wan 2.7 R2V can combine a first frame and reference images; Wan 3.0 and Seedance do not use that combination. See the [provider contracts](docs/provider-api-contracts.md#picture-inputs-for-manual-handoff--手动交接的图片输入).

## Design and repository structure

```text
Story or script  → split into shots → write copy-ready prompts ┐
Existing prompts → preserve prompt text and shot boundaries  ─┤
                   per-shot risk and local model routing  ←──┘
                   → prompt + recommendation → manual use or explicit CLI submission
```

| Path | Responsibility |
| --- | --- |
| [`skills/shotroute/`](skills/shotroute/) | The single distributable Agent Skill and its on-demand references |
| [`src/shotroute/cli.py`](src/shotroute/cli.py) and [`project.py`](src/shotroute/project.py) | CLI entry points, local project records, and the attempt workflow |
| [`src/shotroute/routing/`](src/shotroute/routing/) and [`model_catalog.json`](src/shotroute/model_catalog.json) | Risk heuristics, compatibility and cost ranking, and dated capability/price/quality records |
| [`src/shotroute/providers/`](src/shotroute/providers/) | Vendor-specific requests and response normalization |
| [`tests/`](tests/), [`docs/`](docs/) | Local tests and implementation notes |

See the [architecture notes](docs/architecture.md) and [release checklist](docs/release-checklist.md) for design decisions and acceptance checks.

## Contributing

### Share a case through GitHub Issues

Use ShotRoute for a product video, a narrative short, or a single-shot test, then share what you learned through the [case feedback issue template](https://github.com/Zhu-TianYu/ShotRoute/issues/new?template=case-feedback.md). Planning, prompt-writing, and routing-only feedback is welcome even if you never submitted a generation task.

```text
[Case feedback] Scene or product category / Video model / Duration
```

Include the scene or product category, provider and exact model ID (and version if known), duration and generation settings, the sanitized prompt you used, a public result link and relevant timestamps if available, **what worked**, and **what you want to improve**. Say whether you only routed the prompt, submitted manually on the platform, or used the ShotRoute CLI. If you did not generate a clip, report the recommendation you received instead.

Do not share confidential briefs, unauthorized client assets, personal data, videos that cannot be made public, API keys, or signed result links. Brand names and trademarks belong to their respective owners.

### Submit code changes

Describe the behavior you want to change and how to reproduce it. Follow [AGENTS.md](AGENTS.md), add a local regression test for behavior changes, and update affected English and Chinese docs. Run `python -m unittest discover -s tests -v`; the default suite does not need live credentials or submit paid tasks.

## Boundaries

- Generation is local and shot-by-shot. The adapters support text-to-video and selected first-frame/reference-image modes. There is no reference-video input, web UI, timeline editing, or full-film export.
- The recommender chooses the lowest known estimated cost among eligible catalog candidates. Risk changes the suggested validation strategy, not the price ranking. The catalog does not establish visual quality or style superiority; unevaluated models are marked `not_evaluated`.
- The CLI does not check live account entitlements. Region, model ID, input limits, billing, and output behavior need account-specific verification. Local tests are not live provider acceptance.

## License

ShotRoute’s code, Skills, and project documentation are available under the [MIT License](LICENSE). Third-party provider services, models, and trademarks remain subject to their own terms; the project license does not grant rights to user-provided material.
