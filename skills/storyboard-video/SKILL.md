# Storyboard Video

Turn the user's brief into a shot plan, then execute one shot at a time.

## Workflow

1. Identify missing production constraints; state assumptions when the user has not specified them.
2. Break the brief into independent shots with approximate time ranges and one primary action/camera move each.
3. Record purpose, duration, subjects, action, camera, composition, continuity, audio, and risk per shot.
4. Keep style requirements in the prompt/reference assets. Do not claim a provider is inherently best at a named style.
5. Require explicit provider and exact account-enabled model ID before submission. Do not invent evidence, availability, or price.
6. Submit each shot independently. Re-submitting a shot appends a new attempt, so the user can retry or switch provider/model without losing prior task records.
7. Use `shotroute shot wait` to poll and automatically download the finished output. Remote result links expire.

## CLI

- `shotroute init <name>`
- `shotroute shot add <project> --id <id> --description <text>`
- `shotroute shot list <project>`
- `shotroute shot show <project> <id>`
- `shotroute shot submit <project> <id> --provider alibaba|bytedance --model <exact-model-id> [--duration N] [--ratio R] [--resolution R] [--no-audio]`
- `shotroute shot status <project> <id>`
- `shotroute shot wait <project> <id>`
- `shotroute shot download <project> <id>`

Configure `SHOTROUTE_ALIBABA_API_KEY`, `SHOTROUTE_ALIBABA_WORKSPACE_ID`, and optional `SHOTROUTE_ALIBABA_REGION` for Alibaba. Configure `SHOTROUTE_BYTEDANCE_API_KEY` and optional `SHOTROUTE_BYTEDANCE_BASE_URL` for BytePlus. Existing `DASHSCOPE_API_KEY` and `ARK_API_KEY` variables are also recognized.
