# Architecture

## Product boundary

- Entry point: a Codex Skill that turns a creative brief into an editable shot table and invokes the CLI.
- Execution: local Python CLI; no web UI in the MVP.
- Unit of generation: one shot per task. Editing/assembly is a later product stage.
- Credentials: user-provided vendor keys, one environment variable per vendor.
- Routing: explicit hard constraints first, then evidence-backed quality/cost ranking. Unknown evidence stays unknown.

## Package layout

- `providers/bytedance/`: ByteDance-family API client, task lifecycle, and model metadata.
- `providers/alibaba/`: Alibaba API client, task lifecycle, and model metadata.
- `routing/`: shot requirement extraction and candidate filtering/ranking, vendor-independent.
- `project.py`: local project and shot records.
- `cli.py`: commands and readable/JSON output.

Provider modules own vendor-specific authentication, payloads, task polling, errors, and result URLs. Shared code owns local persistence, routing, retry policy, and downloads. Model-specific facts belong in data records with provenance rather than duplicated API code.

## Capability evidence

A capability record must distinguish interface support from measured output quality; official claims from public and internal evaluation; supported, unsupported and unknown; and include observation date, model/API version, conditions and source. The router must not manufacture scores for missing evidence.

## Shot lifecycle

`draft -> ready -> submitted -> running -> succeeded | failed | expired`

Each shot has its own prompt, requirements, selected provider/model, attempts, provider task ID, timestamps, result path and error summary. Retrying or switching model creates a new attempt. Successful remote results are downloaded promptly because provider URLs expire.

## Provider API contracts

Current endpoint, auth, async task, expiry and download details are recorded in [provider-api-contracts.md](provider-api-contracts.md). Keep live API behavior behind one adapter per vendor and model-specific request builders inside those vendor packages.
