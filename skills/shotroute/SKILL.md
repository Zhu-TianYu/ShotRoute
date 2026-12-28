---
name: shotroute
description: Plan AI video from a story or script, write copy-ready per-shot video prompts, or recommend a model and estimate cost for existing shots or prompts. Use for ShotRoute 分镜、逐镜提示词、选模型、估价, and explicit CLI submission of a selected text-to-video shot.
---

# ShotRoute

One entry point for story-to-shot planning, prompt writing, model recommendations, and optionally submitting a shot. Work in the user's language. Planning and routing are local and never submit a generation task.

## Pick the workflow from the user's input

| Input and intent | What to do | Read |
| --- | --- | --- |
| Story, treatment, dialogue script, or unsegmented brief | Split into shots. Write an actual, standalone prompt for each shot, then route each if recommendations are wanted. | [Storyboard and prompt writing](references/storyboard-video.md); read [routing](references/shot-cost-router.md) for recommendations. |
| Shot list or per-shot briefs, but not finished prompts | Preserve shot IDs/order, fill in missing prompts without re-cutting by default, then route if requested. | [Storyboard and prompt writing](references/storyboard-video.md); [routing](references/shot-cost-router.md) as needed. |
| One finished prompt or several already segmented prompts | Preserve original text, IDs/order, and camera/action choices; extract parameters and route each independently. Do not split or rewrite unless asked. | [Routing](references/shot-cost-router.md) only, unless the user asks for editing or a formal script. |
| Existing ShotRoute shot, explicit submission or status/download request | Use the selected project/shot and saved prompt; clarify only if the target or billable parameters are ambiguous. | [Routing and CLI handoff](references/shot-cost-router.md). |

For mixed input, write only missing prompts and flag any creative or routing assumptions. If intent is implicit, a story defaults to prompts plus per-shot recommendations; an existing prompt defaults to direct recommendation. Honor “prompts only”, “recommend one model only”, and other explicit limits. Do not require a project or install to write prompts; if the CLI/catalog is unavailable, deliver the prompts and mark pricing/routing as unverified rather than inventing results.

## Deliver prompt and route together

For each shot give the ID, editing duration (and generation duration if different), aspect ratio, resolution, and audio mode. When recommending, show the actual model ID, risk and short reason, estimated single-attempt cost/currency and evidence, or the reason no eligible candidate was found. Give alternatives or tradeoffs only when useful.

**Include the exact paste-ready generation prompt for each shot in the same delivery**: show it directly for short results; for long sets, link a Markdown file with an individual copyable block per shot. A route table, brief, or shot title alone is not a prompt. Keep post-production notes and pricing out of the copyable text; preserve them beside the prompt. If the user wants a full 13-field script, provide it as a separate artifact or section, not as a substitute for the generator prompt. For an existing user prompt, this is their original wording unless they approve an edit.

Offer two independent next steps: paste the prompt into the chosen provider yourself, or ask ShotRoute to submit the selected shot. If CLI routing is requested, record the exact prompt as the shot `description`; the CLI sends that field on submit. Only run `shot submit` when the user explicitly asks to generate/submit and the target and parameters are clear. Choosing a model, asking for a prompt, or requesting an estimate is not authorization to submit.
