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

**Default to delivering the result directly in chat.** Give every delivered shot its exact, individually copyable generation prompt in a text block, with its settings and recommendation next to it. A plan summary, route table, or link alone is not the deliverable. Keep post-production notes and pricing outside the prompt block. Preserve an existing user prompt verbatim unless they approve an edit. Show a requested full 13-field script as a separate chat section by default, not as a substitute for the generation prompts.

Deliver the entire plan in one chat reply, from the first shot through the last, even for long scripts. Do not stop after a subset or ask the user to say “continue”. To keep the reply compact, shorten the overview and notes and state shared settings or routing evidence once, marking per-shot exceptions. Keep each shot ID, timing, and full copy-ready prompt; never shorten or paraphrase wording the user asked to preserve. Before sending, check that every planned shot appears exactly once.

Export a Markdown or other deliverable file only if the user asks. Supplying a source script file, or requesting planning or routing, does not imply an export. CLI routing may use temporary records; do not create a persistent project just to return a plan or recommendation. Use an existing or requested project when the user wants its records saved or a shot submitted.

Offer two independent next steps: paste the prompt into the chosen provider yourself, or ask ShotRoute to submit the selected shot. When using the CLI, record the exact prompt as the shot `description`; the CLI sends that field on submit. Only run `shot submit` when the user explicitly asks to generate/submit and the target and parameters are clear. Choosing a model, asking for a prompt, or requesting an estimate is not authorization to submit.
