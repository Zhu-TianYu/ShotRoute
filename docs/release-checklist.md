# MVP release checklist / MVP 发布检查

Local implementation is complete enough for credential-backed acceptance. Live provider acceptance remains pending until the user configures account credentials and enabled model IDs.

本地实现已具备进入账户联调的条件。真实厂商验收仍需用户配置账户凭证和已开通模型 ID。

## Offline Skill acceptance / Skill 离线验收

- Check the README installation prompt for both clients: install from the source checkout and confirm the project Skill directory contains `SKILL.md`, both references, and `LICENSE`. Run CLI help and model listing in an isolated environment when Python is available. No credentials or live requests are needed.
- If publishing the Python package, verify that wheel metadata declares `License-Expression: MIT` and that the wheel includes the license text.
- Give `$shotroute` a short unsegmented story: expect shot IDs, contiguous edit timing, individually copyable prompts, and per-shot recommendations directly in chat when requested. Do not expect a report file or persistent project unless requested.
- Give it a long script: expect every planned shot and its full copy-ready prompt in one chat reply, with no skipped or repeated shot IDs. Check that there is no request for a follow-up to receive the rest. Ask for a Markdown export separately and verify that the file is produced only then.
- Give it finished prompts: expect original text and boundaries, a recommendation per prompt, and no submission. Check the displayed prompt matches the saved CLI `description` when recording a project.
- Use mocks for the explicit submission branch and verify the exact stored prompt is passed to the adapter. Do not use live credentials for this acceptance step.

## Required account configuration / 必需账户配置

- Alibaba: `SHOTROUTE_ALIBABA_API_KEY`, `SHOTROUTE_ALIBABA_WORKSPACE_ID`, `SHOTROUTE_ALIBABA_REGION`.
- BytePlus: `SHOTROUTE_BYTEDANCE_API_KEY`, `SHOTROUTE_BYTEDANCE_BASE_URL`.
- Seedance cross-currency routing: set the explicit current conversion on the route command or `SHOTROUTE_USD_TO_CNY`.

## Acceptance sequence / 验收顺序

1. Run `shotroute provider-status` and `shotroute models`.
2. Create a 5-second simple test shot and run `shotroute shot route ... --risk low --resolution 720P`.
3. Review provider, exact model ID, price source, currency, and one-attempt estimate.
4. Submit only the reviewed shot. Record returned task ID and request ID.
5. Run `shotroute shot wait ...` and verify the MP4 appears in `project/results/<shot-id>/` and is referenced in `project.json`.
6. Repeat once per provider and once per distinct model request family before marking the adapter accepted.
7. Record actual regional price and payload behavior if it differs from the dated catalog.

## Current local verification / 当前本地验证

`python -m unittest discover -s tests -v` covers risk classification, route selection, currency handling, model-specific Alibaba payloads, BytePlus task creation request shape, and route persistence without submitting a task.
