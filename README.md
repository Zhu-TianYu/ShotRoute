# ShotRoute / 镜择

> Local-first tooling for planning AI video shots, choosing a provider per shot, and keeping generated results.
>
> 面向 AI 视频分镜规划的本地优先工具：逐镜选择模型、跟踪任务并及时保存生成结果。

## Overview / 项目简介

ShotRoute is a Codex Skill + CLI. It turns a creative brief into an editable shot plan, then manages each shot as an independent generation task. The MVP does not assemble a finished film.

镜择由 Codex Skill 和本地 CLI 组成：把创意整理成可编辑的分镜计划，并将每个镜头作为独立生成任务管理。MVP 暂不负责剪辑合成整片。

## Product decisions / 产品约定

- **Shot-by-shot workflow / 逐镜工作流:** create, submit, retry, switch models, and download each shot independently.
- **Bring your own keys / 使用自己的 API Key:** configure each provider separately through environment variables or local configuration; secrets do not belong in project shot files.
- **Evidence-backed routing / 有依据的模型路由:** separate official interface support from measured output quality. Store source, model/API version, conditions, and observation date. Unknown evidence stays unknown.
- **Promptly save results / 及时保存结果:** remote result URLs are temporary; successful outputs should be downloaded to the project directory promptly.

## Current status / 当前状态

The local project and shot record CLI is implemented. Current official provider API contracts are documented in `docs/provider-api-contracts.md`; live submission remains the next implementation step. The provider directories are separated by vendor; shared project persistence and routing remain vendor-independent.

本地项目与镜头记录 CLI 已搭建。官方厂商 API 契约已记录在 `docs/provider-api-contracts.md`；下一步实现实际任务提交。厂商目录按供应商拆分，共用的项目持久化与路由逻辑保持独立。

## Install for development / 开发安装

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
shotroute --help
```

## First workflow / 基本流程

```powershell
shotroute init "Rivalry short"
shotroute shot add .\rivalry-short --id shot-01 --description "Slow push-in; the character's expression gradually turns serious."
shotroute shot list .\rivalry-short
shotroute shot show .\rivalry-short shot-01
```

Each shot currently starts in `draft`. Future provider commands will submit, inspect, retry, switch models, and download one shot at a time.

每个镜头当前从 `draft` 状态开始。后续厂商命令会支持逐镜提交、查询、重试、切换模型和下载。

## Project layout / 项目结构

```text
src/shotroute/providers/bytedance/  ByteDance provider adapter / 字节适配器
src/shotroute/providers/alibaba/    Alibaba provider adapter / 阿里适配器
src/shotroute/routing/              Vendor-independent routing / 通用路由
skills/storyboard-video/            Codex storyboard Skill / Codex 分镜 Skill
docs/                               Architecture and API contracts / 架构与 API 契约
```

## Documentation / 文档

- [Architecture / 架构说明](docs/architecture.md)
- [Provider API contracts / 厂商 API 契约](docs/provider-api-contracts.md)
- [Codex Skill](skills/storyboard-video/SKILL.md)
