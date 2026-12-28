---
name: shot-cost-router
description: Assess video-shot generation risk and choose a cost-aware Alibaba Wan/HappyWan or BytePlus Seedance candidate using documented prices and explicit uncertainty.
---

# Shot Cost Router

Analyze each shot before any paid provider request. Treat style references as prompt or image constraints, not as evidence that a model is best at a named style.

## Analyze the shot

Extract: subject count, action intensity, camera movement, facial/detail changes, temporal/identity continuity, output duration, aspect ratio, resolution, and whether generated audio is required, forbidden, or optional.

Classify risk:

- **Low:** one subject or a static scene; one simple camera move; no rapid interaction; weak continuity requirements.
- **Medium:** gradual expression/state change, tracking camera, one subject moving, or an important but short continuity requirement. A slow push-in with a gradually serious expression is medium because the face must change smoothly while identity stays stable.
- **High:** two or more interacting subjects, combat/chase, rapid movement, several simultaneous camera/action changes, or strict continuity across difficult motion.

The CLI has a keyword fallback, but use semantic judgment and pass `--risk low|medium|high` explicitly when the user's shot description gives enough context. If the description lacks details, mark medium and state the missing constraint.

## Route with evidence

1. Confirm the task is text-to-video for this MVP. Reference image/video inputs are not routed yet.
2. Ask the CLI for a cost estimate using the shot duration and requested resolution:

   ```powershell
   shotroute shot route <project> <shot-id> --risk <low|medium|high> --duration <seconds> --resolution <480P|720P|1080P|4K> --audio <any|with|silent> --currency CNY
   ```

3. Explain the selected model, one-attempt estimate, price source/date, excluded candidates, and quality evidence status. Estimates omit retries and input-media charges.
4. Select the lowest known-price compatible candidate. If currencies differ, require an explicit current user-provided conversion (`--fx-usd-to-cny` or `--fx-cny-to-usd`); never assume a conversion rate.
5. Apply the risk policy:
   - Low: budget candidate can proceed to user-approved generation.
   - Medium: recommend one short trial before generating the full shot.
   - High: split the action into simpler shots and trial one representative segment. Do not claim that a more expensive model is empirically better unless matching evaluation evidence exists.
6. If a price or compatibility field is missing, say it is unknown. Do not rank unknown-priced models as cheaper.
7. Routing writes a recommendation only. It never submits a paid task. After the user asks to generate, submit the saved route with `shotroute shot submit <project> <shot-id>` or override `--provider` and `--model`.
8. Use `shotroute shot wait` to poll and download promptly; never expose or persist a full signed result URL in chat or project metadata.

## Evidence boundary

The built-in catalog records provider interface support and official price sources separately from quality. Every model currently has `quality_evidence: not_evaluated` until the project has blind-tested representative shots. Cost is not a quality score. The router selects the cheapest *known-price compatible* candidate; the risk policy changes the validation workflow, not the price ranking.

## Model families

- Alibaba Model Studio: Wan text-to-video and HappyWan.
- BytePlus ModelArk: Seedance text-to-video.

Always pass the exact model ID enabled for the user's account and region. `shotroute models` lists the catalog and price evidence.
