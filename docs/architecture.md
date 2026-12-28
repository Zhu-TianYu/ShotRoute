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

Provider modules own vendor-specific authentication, payloads, task polling, errors, and result URLs. Shared code owns local persistence, routing, retries policy, and downloads. Model-specific facts belong in data records with provenance rather than duplicated API code.

## Capability evidence

A capability record must distinguish:

- interface support from measured output quality;
- official vendor claims from independent/public benchmark and internal evaluation;
- confirmed support, unsupported, and unknown;
- observation date, model/API version, conditions, and source.

A router must not manufacture scores for missing evidence. Initial recommendations should explain constraints and uncertainty rather than emit an opaque “difficulty” number.

## Shot lifecycle (planned)

`draft -> ready -> submitted -> running -> succeeded | failed | expired`

Each shot has its own prompt, requirements, selected provider/model, attempts, provider task ID, timestamps, result path, and error summary. Retrying or switching model creates a new attempt; it does not overwrite prior evidence. Successful remote results are downloaded promptly because provider URLs may expire.

## Decisions still needed before live submission

1. ByteDance product/API: BytePlus ModelArk or another official endpoint, plus account region.
2. Alibaba product/API: Model Studio/Bailian endpoint and account region.
3. Initial supported input contract: text-only, reference images, or both.
4. Whether the first real integration may upload references to vendor storage, and the desired local asset policy.

These choices affect official endpoints and schemas; the directory design does not depend on them.
