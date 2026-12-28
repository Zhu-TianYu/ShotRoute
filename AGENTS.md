# AGENTS.md — ShotRoute

These instructions apply throughout the repository. Start with [README.md](README.md) or [README.zh.md](README.zh.md) for the user workflow and [docs/architecture.md](docs/architecture.md) for design boundaries.

## Names and sources of truth

- Use **ShotRoute** as the project name in every language. Use `shotroute` for the CLI, distribution, Python import, and sole public Skill ID.
- Edit `skills/shotroute/SKILL.md` and its `references/` as the distributable source. Keep the two workflows as references, not separately discoverable Skills. Do not edit installed copies, `.agents/` mirrors, archives, build outputs, or real user projects as a substitute for a source change.
- Read the implementation and relevant tests before changing a documented interface. For provider changes, also read [docs/provider-api-contracts.md](docs/provider-api-contracts.md) and verify the affected details against the provider's official docs.

## Coding conventions

- Keep Python 3.11 compatibility and the standard-library-only runtime unless a dependency is explicitly agreed upon. Follow nearby code: four-space indentation, `snake_case` functions/variables, `pathlib.Path` for local paths, type hints on new interfaces, and UTF-8 for text/JSON.
- Keep CLI parsing and workflow coordination in `cli.py`, local project persistence in `project.py`, eligibility/pricing in `routing/`, and vendor payloads/response parsing in `providers/`. Keep model-specific exceptions in the relevant adapter instead of adding vendor branches throughout shared code.
- Keep changes scoped. Preserve existing CLI flags, exit behavior, and `project.json` compatibility unless the change explicitly calls for migration; document and test any intentional compatibility break. Do not overwrite unrelated work.

## Workflow invariants

- Planning, model listing, and routing run locally and must not submit provider jobs or require credentials. In agent workflows, submit a potentially billable job only after the user asks to generate it. Preserve retry history as separate attempts. For model recommendations, deliver the copy-ready prompt alongside the recommendation; preserve finished user prompts by default and submit only the reviewed text.
- Keep model capabilities, dated price evidence, and empirical quality evidence separate in `model_catalog.json`. Do not infer quality from cost, rank unknown prices as cheap, silently assume an exchange rate, or claim live account availability from the catalog. Risk informs trial strategy, not price ranking.
- Keep credentials in environment variables; use placeholders in fixtures and documentation. Do not commit API keys, signed result URLs, generated user media, or private project records. Do not persist full signed result URLs in project metadata or print them in logs.

## Git commits

- Keep each commit focused on one logical change. Review the staged diff and leave unrelated edits, private test projects, and generated assets out of the commit.
- Use `type(scope): imperative summary` with a meaningful scope, for example `feat(skill): unify shot planning and routing`. Separate the summary from the body with a blank line.
- For non-trivial changes, use the body to explain why the change is needed, what behavior or boundaries changed, and how it was verified. Use a separate commit for unrelated licensing or release work.

## Verification and documentation

- Write documentation and Skill instructions as standalone descriptions of the current workflow. Put the intended behavior in direct terms and update affected examples, checklists, and cross-references together.
- Run `python -m unittest discover -s tests -v` after installing the CLI. For a source checkout without an editable install, add `src/` to `PYTHONPATH` before running the suite. Keep ordinary tests offline: mock provider HTTP calls and use disposable project directories. Do not submit paid tasks as part of routine verification.
- Add or update regression tests when changing behavior: cover affected compatibility and cost rules, persisted routing/attempt records, or model-specific request and response shapes. For CLI examples, smoke-test commands on a disposable project without credentials and verify that routing saves a recommendation without adding an attempt.
- Keep [README.md](README.md) and [README.zh.md](README.zh.md) aligned when changing setup, commands, capabilities, or boundaries. Update the affected Skill and architecture/provider/release docs in the same change when their behavior or acceptance criteria change. Distinguish local mocks from credential-backed acceptance and report the checks actually run.
