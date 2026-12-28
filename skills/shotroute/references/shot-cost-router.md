# Shot risk, cost routing, and CLI handoff

Use this reference for existing prompts, per-shot recommendations, and CLI submit/status/download. Route without a live provider request. Keep original prompts and existing shot boundaries intact unless the user requests an edit.

## Assess and recommend

- Extract the number of subjects, visible movement and interaction, facial/detail changes, camera, continuity, duration, aspect ratio, resolution, and audio requirements. A sound added in post does not mean the generated shot requires audio. Treat a reference asset as a writing aid; do not claim the current text-to-video adapters upload it.
- **Low:** static or simple single-subject action and limited continuity constraints. Recommend a compatible budget candidate for an authorized test.
- **Medium:** noticeable tracking, moving subject, gradual expression change, or important short continuity. Recommend a short trial; when uncertain, state what is missing. **High:** interacting subjects, difficult hand/object interactions, rapid movement, or strict continuity across multiple changes. Suggest a split or representative test without overwriting an existing prompt.
- For a story-plan table, put the level and its concrete reason together in the risk cell, for example `低｜固定雨景，只有雨滴和倒影变化`, `中｜单人转身并保持身份连续`, or `高｜两人同时互动且手部需准确接触`. Use semantic assessment and pass `--risk low|medium|high` when there is enough context; `auto` is the CLI fallback. Filter known catalog constraints such as output duration, resolution, audio, and price/region. `--ratio` stores the intended output ratio; verify provider/model support separately before billing. Do not silently change duration, audio, or other requirements to get a cheaper result.
- Recommend the lowest known single-attempt price among eligible catalog candidates. Show the exact model ID, estimate and currency, the dated catalog/source, and whether quality is evaluated. Cost is not quality; a more expensive model is not inherently better for a difficult shot or style. An unknown price is not zero. Do not compare currencies without an explicit conversion rate; show separate estimates if useful, not a combined ranking. The CLI does not verify live account entitlements.

## Record and route

Use an existing project/shot when the user wants to work on that project and it already stores the right prompt. For chat-only recommendations, use a disposable local project if the CLI needs a shot record; do not treat that record as a deliverable. Use durable records when the user asks to save a project or submit a shot. If using `--prompt-file`, write only the text intended for generation in a UTF-8 `.txt` file, without code fences, note headings, or routing metadata. Use lowercase CLI shot IDs for new provider records (e.g. `s01`) and map them to the displayed IDs; preserve existing IDs exactly.

```text
shotroute init <project-name>
shotroute shot add <project> --id <shot-id> --duration <generation-seconds> --prompt-file <prompt.txt>
shotroute shot route <project> <shot-id> --risk <level> --duration <generation-seconds> --resolution <resolution> --ratio <ratio> --audio <any|with|silent> --currency <CNY|USD>
shotroute shot show <project> <shot-id>
```

If `shotroute` is not on PATH, first check the current project root for the project-local install at `.venv-shotroute/Scripts/shotroute.exe` (Windows) or `.venv-shotroute/bin/shotroute` (macOS/Linux). If only a source checkout is available, add its `src/` to `PYTHONPATH` and run `python -m shotroute.cli` in place of `shotroute`. On Windows, set `PYTHONUTF8=1` in the running shell if its output encoding cannot handle multilingual text.

Use the directory printed by `init`. `--description` remains available for a short inline prompt. `shot show` lets you check the exact saved `description` and route. If reusing a project and a saved shot has different wording from the chosen prompt, don't submit the stale version or overwrite it silently: record the new text under a new ID and make the mapping explicit. If neither router nor catalog is available, keep the handoff prompt and mark pricing unverified.

## Manual and CLI handoff

- **Manual:** supply the exact copy-ready text, model ID if available, and the parameters needed to reproduce the recommendation. Separate post-only sound and editing instructions. Manual and CLI requests share the same input text, not necessarily the same provider-side defaults or output. Do not presume the user used ShotRoute's CLI.
- **CLI:** only after an explicit request to submit/generate, verify the project, shot, prompt, selected model, generation duration, ratio, resolution, audio, and provider account configuration. When a billable choice is unresolved, ask before submitting. Use `shotroute provider-status` for a configuration check, then `shotroute shot submit <project> <shot-id>` for the saved route. Explicit `--provider`/`--model` overrides are supported; do not substitute on your own. `shotroute shot wait <project> <shot-id>` polls and downloads the latest result; after a timeout, use `shot status` or wait again, not automatic resubmission. Keep credentials and full signed URLs out of the chat and project records.
