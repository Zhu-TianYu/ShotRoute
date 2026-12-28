# Provider API Contracts / 厂商 API 契约

**Research date / 调研日期: 2026-12-28**

This document records current official HTTP contracts for the MVP provider adapters. It is implementation input, not a claim that live generation has been enabled. Configure each key, product, workspace/project and region independently; a key and endpoint must belong to the same provider region.

本文记录 MVP 厂商适配器所需的官方 HTTP 契约。它是实现依据，不表示已启用实际生成。API Key、产品、工作空间/项目和区域需分别配置；密钥与 endpoint 必须属于匹配的厂商区域。

## MVP model scope / MVP 模型范围

- Alibaba Model Studio: Wan and HappyWan families. Wan 3.0, Wan 2.7 text-to-video, legacy Wan text-to-video, and HappyWan have model-specific request builders. Keep exact model IDs configurable and validate them against the target account/region before submission.
- ByteDance BytePlus ModelArk: Seedance family. Model IDs are account/region dependent; configure the exact enabled IDs rather than assuming all versions are available.
- Show family names in the catalog, but resolve each submission to an explicit model ID. Persist the resolved ID and API version with every attempt.

阿里云百炼：Wan 与 HappyWan 系列。Wan 3.0、Wan 2.7 文生视频、旧版 Wan 文生视频及 HappyWan 使用各自的请求构造器；具体模型 ID 保持可配置，并在提交前按目标账户/区域核验。
字节 BytePlus ModelArk：Seedance 系列。模型 ID 取决于账户和区域；应配置账户实际开通的 ID，不假设所有版本都可用。
目录展示系列名，但提交任务时必须解析成明确模型 ID；每次尝试都保存最终 ID 和 API 版本。
### Alibaba text-to-video model routing / 阿里文生视频模型路由

The current adapter has separate builders for Wan 2.7 T2V, Wan 3.0, legacy Wan T2V (`wan2.6-t2v`, `wan2.5-t2v-preview`, `wan2.2-t2v-plus`, `wanx2.1-t2v-*`), and HappyWan IDs (`happywan`, `happywan-prime`, `happywan-prime-us`). Image/video-reference modes are not yet included.

当前适配器按 Wan 2.7 T2V、Wan 3.0、旧版 Wan T2V（`wan2.6-t2v`、`wan2.5-t2v-preview`、`wan2.2-t2v-plus`、`wanx2.1-t2v-*`）及 HappyWan ID（`happywan`、`happywan-prime`、`happywan-prime-us`）分别构造请求。首版未包含图像/视频参考输入模式。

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

## Pricing and routing snapshot / 价格与路由快照

Model-specific official list prices are stored with currency, region, resolution, unit, source, and catalog date in `src/shotroute/model_catalog.json`. Route comparisons across CNY and USD require an explicit conversion rate. The estimate is one text-to-video attempt and excludes retries and input media.

按模型、币种、区域、分辨率和秒计价的官方公开价记录在 `src/shotroute/model_catalog.json`，并保留来源与目录日期。人民币和美元候选需要显式汇率才能跨币种比较。估算是一次文生视频费用，不含重试与输入素材费用。

## Shared implementation requirements / 共用实现要求

1. Store provider, region, product, model ID, API version, task ID, submission time and normalized status per attempt.
2. Use bounded polling with backoff and a clear user-facing status; do not create a new paid task just because a status read timed out.
3. Download to a temporary file, verify a successful HTTP response and non-empty content, then atomically move to `project/results/<shot-id>/<attempt-id>.mp4`.
4. Persist download deadline and local result path. Never log bearer keys or complete signed result URLs.
5. Treat retries as new attempts and show expected price only when the applicable official price formula and inputs are known.
6. Validate model-specific fields locally before submission; retain request ID and provider error code/message on failure.

## Questions for implementation / 实现前待定

- Which BytePlus account region and which enabled Seedance model IDs will be used?
- Which Alibaba Model Studio region and workspace ID will be used for Wan and HappyWan?
- Should MVP accept text-only prompts first, or include reference image/video upload immediately?
- Verify the account-enabled exact model IDs and region during authenticated acceptance.

## Official sources / 官方来源

- BytePlus create task: https://docs.byteplus.com/en/docs/modelark/create-video-generation-task-api?redirect=1
- BytePlus retrieve task: https://docs.byteplus.com/en/docs/modelark/get-video-generation-task-api
- BytePlus pricing: https://docs.byteplus.com/en/docs/modelark/model-pricing
- Alibaba Wan 3.0 API: https://help.aliyun.com/en/model-studio/wan3-video-generation-api-reference
- Alibaba Wan 3.0 guide: https://help.aliyun.com/en/model-studio/wan3-video-generation-guide
- Alibaba Wan 2.7 T2V API: https://help.aliyun.com/en/model-studio/text-to-video-api-reference
- Alibaba legacy Wan T2V API: https://help.aliyun.com/en/model-studio/legacy-wan-text-to-video-api-reference
- Alibaba HappyWan API: https://help.aliyun.com/en/model-studio/happywan-video-generation-api-reference
