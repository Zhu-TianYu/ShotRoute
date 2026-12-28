# Architecture

## Product boundary

- Entry: one Agent Skill, `shotroute`, for Codex and Claude Code. Its storyboard/prompt-writing and routing references are loaded on demand.
- Execution: local Python CLI; no web UI in the MVP.
- Generation unit: one shot per task; full-film assembly is later work.
- Credentials: user-provided provider keys, kept in shell environment.
- Supported input: text-to-video. Reference media upload is not implemented.

## Routing flow

1. A story or script becomes shot records and standalone prompts via the storyboard reference. Existing prompts keep their wording and shot boundaries unless edits are requested.
2. The Skill assesses each shot and returns the copy-ready prompt with its recommendation in chat by default. All shots are included in one reply, with shared settings stated once where appropriate. File export is opt-in. The CLI stores the exact prompt as the shot `description` (inline or via `--prompt-file`). Chat-only recommendations can use disposable records, while submission or an explicit save uses a durable project.
3. `shotroute shot route` filters the versioned local model catalog by task/resolution and account region, then compares official per-second list prices in the selected currency.
4. Cross-currency comparisons require a caller-supplied rate. The CLI never fetches or silently assumes an FX rate.
5. The cheapest known-price compatible candidate is saved as a recommendation. It is not submitted automatically.
6. Risk changes the validation workflow: low can use a budget candidate; medium recommends a short trial; high recommends splitting the action and trialing a representative segment.

The catalog separates API capabilities, official pricing, and empirical quality evidence. Currently quality is `not_evaluated`; price is never treated as a quality score. The built-in rules are a fallback for when an agent does not supply a semantic risk label.

## Package layout

- `providers/bytedance/`: BytePlus ModelArk authentication, Seedance tasks, response normalization.
- `providers/alibaba/`: Model Studio Wan/HappyWan model-specific payload builders and task lifecycle.
- `routing/`: risk fallback, region/currency-aware cost comparison, recommendations.
- `model_catalog.json`: dated model, capability, price-source, and evaluation-status records.
- `project.py`: local project and shot records.
- `cli.py`: route, submit, status, wait, download, model list, and provider configuration commands.
- `skills/shotroute/`: the public Skill plus the storyboard/prompt and routing references.
- [Installation](../README.md#install-by-asking-your-agent) uses a copyable agent request and the repository source.

Provider modules own vendor-specific payloads and task IDs. Shared code owns project persistence, polling flow, and downloads. Each retry is a new attempt and preserves earlier task metadata.

## Limits before release

- Live submission, response variations, billing, and downloads have not been verified against this user's credentials/regions yet.
- Price records are dated list-price snapshots. Account discounts, input-media fees, and retry cost are not included.
- No internal blind-test data exists yet. Quality evidence remains explicitly not evaluated.
- The CLI requires exact enabled model IDs; it does not query a provider account for model availability.
