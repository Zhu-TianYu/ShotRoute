---
name: storyboard-video
description: Turn a creative video brief into an editable shot plan and coordinate risk-aware per-shot generation with ShotRoute.
---

# Storyboard Video

Turn the user's brief into an editable shot plan. Keep style constraints in the shot prompt and references. Do not claim a provider is naturally best at a named style.

## Workflow

1. Identify production constraints: duration, aspect ratio, dialogue/audio, style guide, and available character references. State sensible assumptions when unspecified.
2. Split the brief into shots, each with one primary action or camera move, approximate duration, purpose, subjects, composition, continuity notes, and audio requirement.
3. Create a ShotRoute project and shot records. Preserve pauses and negative space where they support the scene.
4. Invoke the `shot-cost-router` Skill for each shot. Let it assess risk and route using price and interface evidence, then show its recommendation to the user.
5. Routing is a recommendation only. Submit only when the user has requested generation. Use the saved route to submit or ask for a provider/model override when price currency or capabilities are unresolved.
6. Keep retries and model switches as separate attempts on the same shot. Use `shotroute shot wait` to poll and automatically download the output.

## CLI entry points

- `shotroute init <name>`
- `shotroute shot add <project> --id <id> --description <text> [--duration N]`
- `shotroute shot route <project> <id> --risk <low|medium|high> --audio <any|with|silent>`
- `shotroute shot submit <project> <id>` uses the saved route
- `shotroute shot status|wait|download <project> <id>`
- `shotroute models [--provider alibaba|bytedance]`

Provider credentials are user-supplied environment variables listed in `.env.example`. The CLI does not read `.env` files automatically.
