# Provider API Contracts / 厂商 API 契约

**Research date / 调研日期: 2026-12-28**

This document records current official HTTP contracts for the MVP provider adapters. It is implementation input, not a claim that live generation has been enabled. Configure each key, product, workspace/project and region independently; a key and endpoint must belong to the same provider region.

本文记录 MVP 厂商适配器所需的官方 HTTP 契约。它是实现依据，不表示已启用实际生成。API Key、产品、工作空间/项目和区域需分别配置；密钥与 endpoint 必须属于匹配的厂商区域。

## ByteDance: BytePlus ModelArk / 字节：BytePlus ModelArk

The current documented video task API is asynchronous:

当前文档中的视频任务 API 为异步接口：

- Create (Singapore example): `POST https://ark.ap-southeast.bytepluses.com/api/v3/contents/generations/tasks`; choose the host for the account region.
- Retrieve (Singapore example): `GET https://ark.ap-southeast.bytepluses.com/api/v3/contents/generations/tasks/{id}`; choose the host for the account region.
- Auth: bearer API key (`Authorization: Bearer ...`)
- Request: model ID plus content/input and model-specific generation parameters; schemas vary by model series and task type.
- Status: queued/running/succeeded/failed/expired (exact values should be normalized by the adapter).
- Result: `content.video_url`; URL validity is 24 hours. Current docs state Seedance 2.5/2.6 outputs can be downloaded up to 100 times.
- Non-draft task IDs are valid for seven days. Draft video task IDs created from October 28, 2026 10:00 UTC+8 are valid for 14 days; older draft IDs are valid for seven days.
- Optional callback URL is documented for status notifications.

Implement the adapter around a small protocol interface (`submit`, `get_task`, `download_result`) and preserve the raw provider response for diagnostics with signed URLs redacted.

适配器应实现精简协议（`submit`、`get_task`、`download_result`），并为诊断保留脱敏后的厂商原始响应。

## Alibaba Cloud Model Studio / 阿里云百炼

The documented Wan 3.0 HTTP video flow is asynchronous. Official docs list Singapore, Beijing, Virginia, Tokyo, Frankfurt, and Hong Kong endpoint regions; use the endpoint, model, workspace ID, and key for the same region:

文档中的 Wan 3.0 HTTP 视频流程为异步接口：

- Create: `POST https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`
- Retrieve: `GET https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/tasks/{task_id}`
- Auth: `Authorization: Bearer <API_KEY>` and `X-DashScope-Async: enable`.
- Request: model name plus input prompt and model-specific parameters; optional media/reference modes have constraints and cannot all be combined.
- Status: `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`.
- Polling guidance: about 15 seconds; generation commonly takes minutes.
- Task ID and successful result URL are valid for 24 hours. Download successful output immediately.
- Model, endpoint and API key must match a supported region.

The adapter should preserve model-specific request builders rather than treat all Wan models as identical.

适配器应为具体 Wan 模型保留独立请求构造逻辑，不能假设所有 Wan 模型参数完全相同。

## Shared implementation requirements / 共用实现要求

1. Store provider, region, product, model ID, API version, task ID, submission time and normalized status per attempt.
2. Use bounded polling with backoff and a clear user-facing status; do not create a new paid task just because a status read timed out.
3. Download to a temporary file, verify a successful HTTP response and non-empty content, then atomically move to `project/results/<shot-id>/<attempt-id>.mp4`.
4. Persist download deadline and local result path. Never log bearer keys or complete signed result URLs.
5. Treat retries as new attempts and show expected price only when the applicable official price formula and inputs are known.
6. Validate model-specific fields locally before submission; retain request ID and provider error code/message on failure.

## Questions for implementation / 实现前待定

- Which BytePlus account region and inference endpoint/model IDs will be used?
- Which Alibaba Model Studio region and workspace ID will be used?
- Should MVP accept text-only prompts first, or include reference image/video upload immediately?
- Which model IDs should ship as the first supported set?

## Official sources / 官方来源

- BytePlus create task: https://docs.byteplus.com/en/docs/modelark/create-video-generation-task-api?redirect=1
- BytePlus retrieve task: https://docs.byteplus.com/en/docs/modelark/get-video-generation-task-api
- BytePlus pricing: https://docs.byteplus.com/en/docs/modelark/model-pricing
- Alibaba Wan 3.0 API: https://help.aliyun.com/en/model-studio/wan3-video-generation-api-reference
- Alibaba Wan 3.0 guide: https://help.aliyun.com/en/model-studio/wan3-video-generation-guide


