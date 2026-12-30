# MVP release checklist / MVP 发布检查

Local implementation is complete enough for credential-backed acceptance. Live provider acceptance remains pending until the user configures account credentials and enabled model IDs.

本地实现已具备进入账户联调的条件。真实厂商验收仍需用户配置账户凭证和已开通模型 ID。

## Offline Skill acceptance / Skill 离线验收

- Check the README installation prompt for both clients: install from the source checkout and confirm the project Skill directory contains `SKILL.md`, both references, and `LICENSE`. Run CLI help and model listing in an isolated environment when Python is available. No credentials or live requests are needed.
- If publishing the Python package, verify that wheel metadata declares `License-Expression: MIT` and that the wheel includes the license text.
- Check that recurring visual assets appear before the shot table, with a copy-ready image prompt for each asset still to be made. Check that each shot names the relevant reference images in upload order and that any numbered visual roles in the prompt match that order.
- Check short and long story plans for a complete, ordered three-column table: shot, copy-ready prompt, and risk difficulty. Verify all shot IDs appear once.
- Check story prompts for dialogue and relevant generated sound by default, no subtitles or on-screen text, and the subject, setting, composition, action, camera, lighting, and closing image.
- Verify every risk cell includes a low/medium/high level and a concrete difficulty reason.
- Plan a door action using only ordinary references: the medium shot ends with the right hand starting to press a brass lever; the insert opens with the lever already partly pressed and continues the action. Both states belong in the respective video prompts; the external hard cut belongs in the edit handoff. No extracted frame is needed. Also check a clip with an internal cut: the prompt specifies the relative time and shows what appears on both sides of the cut.
- When exact-image continuation is requested, check that `first_frame` uses the selected edit-out (pending if unselected). A location jump must not inherit the previous location's image as its first frame. Check that the first clip has a clear opening and the last has a defined ending.
- Check that the reference plan sits outside the three-column table and required images are persisted with the correct role for CLI handoff and never routed or submitted as text-only. Check Alibaba item `type` and Seedance item `role` separately and enforce model-specific combination rules in the handoff.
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
8. Separately review each chosen image-mode model and price, then exercise a first-frame continuation and a reference-only cut. Inspect response, download, visual continuity, and regional billing. Never assume a text-only receipt validates image modes.

## Current local verification / 当前本地验证

`python -m unittest discover -s tests -v` covers risk classification, route selection, currency handling, model-specific Alibaba payloads, BytePlus task creation request shape, image-mode routing, separate price-evidence scope/FX, and role serialization, redaction of media submission errors, mocked FFmpeg extraction and take selection, and route persistence without submitting a task. A local FFmpeg smoke test can extract distinct cut-out and tail frames from a synthetic clip; provider calls remain mocked.
