---
name: storyboard-video
description: Plan a video brief into independent shots and use ShotRoute to record, inspect, and later generate each shot with an evidence-backed cost-aware provider choice.
---

# Storyboard Video

Turn the user's brief into a shot plan, not a single long generation prompt.

## Workflow

1. Ask only for missing production constraints that change the shot plan: target duration, aspect ratio, visual reference/style guide, dialogue/audio, and whether character reference assets exist. If the user has not specified them, state practical assumptions in the plan and continue.
2. Break the brief into shots with approximate time ranges. Each shot should express one primary action or camera move. Preserve pauses and negative space where they serve the scene.
3. For every shot, record: purpose, duration, subjects, action, camera, composition, continuity requirements, audio requirement, and risk notes.
4. Separate creative/style requirements from provider capability claims. Treat a style guide or authorized reference assets as constraints for generation; do not claim that a provider is inherently best at a named style.
5. Route only from verified capability data and evaluations. Prefer a lower-cost candidate when it meets hard requirements and similar-shot evidence supports it. If evidence or price is missing, say so and offer a short test generation; never invent success rates or prices.
6. Use the CLI to create and inspect the project and individual shots. Keep each generation, retry, model switch, and download attached to the shot ID.
7. After a task succeeds, download the result promptly to the project directory and report its local path. Treat remote result URLs as temporary.

## Current CLI surface

- `shotroute init <name>` creates a local project.
- `shotroute shot add <project> --id <id> --description <text>` records a shot.
- `shotroute shot list <project>` and `shotroute shot show <project> <id>` inspect it.

Live provider submission is not available until the configured official provider product/region and model contracts are verified. Do not represent a recorded shot as submitted or generated.

