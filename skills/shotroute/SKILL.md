---
name: shotroute
description: Plan AI video from a story or script, write copy-ready per-shot video prompts, or recommend a model and estimate cost for existing shots or prompts. Use for ShotRoute 分镜、逐镜提示词、选模型、估价, and explicit CLI submission of a selected text or image-guided shot.
---

# ShotRoute

One entry point for story-to-shot planning, prompt writing, model recommendations, and optionally submitting a shot. Work in the user's language. Planning and routing are local and never submit a generation task.

## Pick the workflow from the user's input

| Input and intent | What to do | Read |
| --- | --- | --- |
| Story, treatment, dialogue script, or unsegmented brief | Split into shots. Write a detailed, standalone generation prompt for each shot, then route each if recommendations are wanted. | [Storyboard and prompt writing](references/storyboard-video.md); read [routing](references/shot-cost-router.md) for recommendations. |
| Shot list or per-shot briefs, but not finished prompts | Preserve shot IDs/order, fill in missing prompts without re-cutting by default, then route if requested. | [Storyboard and prompt writing](references/storyboard-video.md); [routing](references/shot-cost-router.md) as needed. |
| One finished prompt or several already segmented prompts | Preserve original text, IDs/order, and camera/action choices; extract parameters and route each independently. Do not split or rewrite unless asked. | [Routing](references/shot-cost-router.md) only, unless the user asks for editing or a formal script. |
| Existing ShotRoute shot, explicit submission or status/download request | Use the selected project/shot and saved prompt; clarify only if the target or billable parameters are ambiguous. | [Routing and CLI handoff](references/shot-cost-router.md). |

For mixed input, write only missing prompts and flag any creative or routing assumptions. If intent is implicit, a story defaults to prompts plus per-shot recommendations; an existing prompt defaults to direct recommendation. Honor “prompts only”, “recommend one model only”, and other explicit limits. Do not require a project or install to write prompts; if the CLI/catalog is unavailable, deliver the prompts and mark pricing/routing as unverified rather than inventing results.

## Deliver prompt and route together

For each shot give the ID, editing duration (and generation duration if different), aspect ratio, resolution, and audio mode. When recommending, show the actual model ID, risk and short reason, estimated single-attempt cost/currency and evidence, or the reason no eligible candidate was found. Give alternatives or tradeoffs only when useful.

For story-to-video planning, put all shots in one three-column table: `镜头`, `可直接复制的提示词`, and `风险难度`. Include each shot ID and edit time in the first column. Put the full, standalone prompt in the second column and the level plus the reason for that level together in the third column. Keep model recommendations and cost evidence outside the table so its three columns remain stable. Present all rows in order in one reply; include each planned shot once. Present a requested 13-field production script in a separate section. After the table, add a [shot continuity and reference plan](references/storyboard-video.md#plan-cuts-and-picture-references) when shots continue from, or share visual elements with, another shot. Keep asset IDs, attach instructions, and edit points outside the copy-ready prompt; describe the visual constraints in the prompt itself.

Use the [per-shot content checklist](references/storyboard-video.md#compile-one-prompt-per-shot) when writing prompts. For story-planning prompts, include the intended spoken dialogue and relevant generated sound by default; use the source dialogue language or the user-requested language. State that the generated picture has no subtitles, captions, or on-screen text. Use audio generation when the selected candidate supports it and report any audio limitation. When routing an existing prompt, preserve its wording and stated audio requirements unless editing is requested.

Provide file exports on request. Use temporary records for chat-only CLI routing and durable project records for saving or submitting shots.

Offer manual provider handoff or explicit CLI submission. For an image-guided shot, hand off prompt and image roles separately. Save inputs with `shot media` for a durable project; inspect the selection and use an explicit compatible provider/model when submitting. Show a price only when the catalog has evidence scoped to the image mode and settings; otherwise mark it unverified. When using the CLI, record the exact prompt as the shot `description`; the CLI sends that field on submit. Only run `shot submit` when the user explicitly asks to generate/submit and the target and parameters are clear. Choosing a model, asking for a prompt, or requesting an estimate is not authorization to submit.
