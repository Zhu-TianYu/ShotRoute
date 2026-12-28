# ShotRoute

[English](README.md)

**把 AI 视频拆成可以逐镜验证的方案，在花钱生成之前看清风险和单次成本。** ShotRoute 由一个 Codex Skill 和一个本地 Python CLI 组成。你可以从一句创意开始，得到可编辑的镜头记录，再决定哪些镜头值得用自己的厂商账户生成。

## 它解决什么问题？

- **创意不等于可执行的分镜。** 把「拍一段有氛围的短片」拆成有主动作、镜头运动、时长、连续性和声音要求的镜头。
- **高难镜头容易反复烧预算。** 先评估生成风险：低风险镜头可以尝试兼容的经济档候选，中风险先做短测，高风险先拆动作再试代表性片段。
- **价格不等于画质。** 用有出处的单次价格筛选候选，不把报价当成质量证据，也不把某种风格与特定模型强行绑定。
- **换模型或重试后，很难找回当时的设置。** 在 `project.json` 中保留每个镜头的路由建议、各次生成记录、任务 ID 和本地成品路径。

## 一个 Skill，两种用法

只需调用 [`$shotroute`](skills/shotroute/SKILL.md)。它会按输入读取所需参考：

| 你手上有什么 | ShotRoute 交付什么 |
| --- | --- |
| 故事、剧本或一句创意 | 可编辑分镜和每镜可直接复制的生成提示词，按 [SEALCaM 逐镜写作规则](skills/shotroute/references/storyboard-video.md) 撰写。需要时把风险、模型和单次估价与提示词一起交付。 |
| 已写好的提示词，或有编号的镜头清单 | [逐镜风险评估、推荐模型和估价](skills/shotroute/references/shot-cost-router.md)。已有成稿默认保留原文和镜头边界；只有镜头提纲时可以补写提示词。 |

你可以复制提示词去平台自己提交，也可以明确让 ShotRoute 用 CLI 提交同一份文本。不使用 Codex 也能单独运行 CLI。

## 安装

### 1. 安装 CLI

需要 Git 和 Python 3.11 或更新版本。以下示例使用 PowerShell，后续命令在已激活虚拟环境的同一终端运行：

```powershell
git clone https://github.com/Zhu-TianYu/ShotRoute.git
cd ShotRoute
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
shotroute --help
```

macOS / Linux 用户克隆并进入仓库后，使用 `python3 -m venv .venv` 和 `source .venv/bin/activate`，再运行 `python -m pip install -e .`。

### 2. 安装 Codex Skill（只用 CLI 可跳过）

在仓库根目录的 PowerShell 中任选一种：

```powershell
.\scripts\install-codex-skills.ps1                # 用户级：$HOME/.agents/skills
.\scripts\install-codex-skills.ps1 -Scope Project # 项目级：本仓库的 .agents/skills
```

macOS / Linux 用户手动复制时，要带上 `references/`：

```bash
mkdir -p "$HOME/.agents/skills"
cp -R skills/shotroute "$HOME/.agents/skills/"
```

安装后新开一个 Codex 会话，并确保其终端可以运行 `shotroute`。旧版用户可以备份或移走原来的 `storyboard-video`、`shot-cost-router` 安装副本；新版不再单独分发它们，安装脚本也不会删除已有自定义 Skill。`./scripts/package-skills.ps1` 仍生成 `dist/shotroute-codex-skills.zip`，包含 `shotroute/`、参考文件和 `LICENSE`，不包含 CLI。

## 快速开始：没有 API Key 也能做分镜和路由

### 在 Codex 中使用

```text
请用 $shotroute 规划一段 15 秒、16:9 的短片：一位旅客在站台等车，
看到末班车的车灯靠近后站了起来。
请给我每镜可直接复制的提示词、风险、推荐模型和单次成本，先不要提交。
```

已有成稿时：

```text
请用 $shotroute 帮我选模型：5 秒、720P、16:9、无声。
我的提示词是「低机位固定特写，雨滴打碎积水中的暖黄路灯倒影」。
保留原提示词，把它和模型推荐一起发给我，不用重写或提交。
```

### 在终端中使用

选择一个没有非空 `bus-stop-demo` 目录的位置，运行以下命令一次：

```powershell
shotroute init "Bus stop demo"
shotroute shot add ./bus-stop-demo --id shot-01 --duration 5 --description "镜头缓慢推近，一位旅客察觉画外的灯光，抬头看过去。"
shotroute shot route ./bus-stop-demo shot-01 --risk medium --duration 5 --resolution 720P --ratio 16:9 --audio any --currency CNY
shotroute shot show ./bus-stop-demo shot-01
```

完整、多行提示词可以存为 UTF-8 文件，再用 `shotroute shot add ./bus-stop-demo --id shot-02 --duration 5 --prompt-file ./shot-02.txt` 建镜。CLI 会把文件原文保存为镜头描述，提交时也用该文本。如果 Windows 终端使用旧编码，导致中文输出乱码或报错，先运行 `$env:PYTHONUTF8 = "1"`。

`init` 会打印实际创建的目录，后续以该路径为准；不含 ASCII 字母或数字的项目名目前会回退到 `video-project`。路由结果保存在 `bus-stop-demo/project.json`，包括可用时的推荐候选、成本与依据，以及与风险对应的试生成策略。`shotroute models` 展示本地目录中的模型 ID 与价格，不代表账户已开通这些模型。

## 提交文生视频（可选，可能产生费用）

当前适配阿里云百炼 Wan/HappyWan 与 BytePlus ModelArk Seedance。看过路由结果、确认账户和地域已开通对应模型 ID 后，在当前终端配置自己的厂商变量。CLI 不会自动读取 `.env`。

| 厂商适配器 | 环境变量 |
| --- | --- |
| 阿里云百炼（`alibaba`） | `SHOTROUTE_ALIBABA_API_KEY`、`SHOTROUTE_ALIBABA_WORKSPACE_ID`、`SHOTROUTE_ALIBABA_REGION` |
| BytePlus（`bytedance`） | `SHOTROUTE_BYTEDANCE_API_KEY`、`SHOTROUTE_BYTEDANCE_BASE_URL` |

变量名及默认值见 [`.env.example`](.env.example)，接口细节见[厂商 API 契约](docs/provider-api-contracts.md)。`shotroute provider-status` 检查本地配置，不验证账户是否有权限提交指定模型。

```powershell
shotroute provider-status
shotroute shot submit ./bus-stop-demo shot-01
shotroute shot wait ./bus-stop-demo shot-01
```

`submit` 才会向厂商发起计费请求；`route` 不会。`wait` 轮询最近一次任务，并把 MP4 下载到项目内的 `results/<镜头 ID>/<尝试 ID>.mp4`。等待超时后，可再次运行 `shot status` 或 `shot wait`，不必重新提交。再次提交会创建一条独立的尝试记录。

跨 CNY/USD 比价时，使用 `--fx-usd-to-cny` 或 `--fx-cny-to-usd` 提供当前汇率，也可设置 [`.env.example`](.env.example) 中对应的环境变量。未提供汇率时，其他币种的候选不参与排名。估算基于已记录日期的公开单次价格，不是账单报价；不含重试、账户折扣和输入素材费用。

## 设计结构

```text
故事 / 剧本 → 拆镜并写逐镜提示词 ┐
已有提示词 → 保留原文和镜头边界 ─┤
             本地逐镜评估与路由 ←┘
             → 提示词 + 推荐 → 自己提交或明确委托 CLI 提交
```

| 路径 | 职责 |
| --- | --- |
| [`skills/shotroute/`](skills/shotroute/) | 唯一分发的 Skill 入口及按需读取的参考 |
| [`src/shotroute/cli.py`](src/shotroute/cli.py) 与 [`project.py`](src/shotroute/project.py) | CLI 入口、本地项目记录、生成尝试的管理流程 |
| [`src/shotroute/routing/`](src/shotroute/routing/) 与 [`model_catalog.json`](src/shotroute/model_catalog.json) | 风险规则、兼容性筛选和成本排序，以及带日期的能力、价格和质量证据 |
| [`src/shotroute/providers/`](src/shotroute/providers/) | 各厂商的请求构造和响应解析 |
| [`scripts/`](scripts/)、[`tests/`](tests/)、[`docs/`](docs/) | Skill 安装与打包、本地测试和技术说明 |

更多设计决策和验收步骤见[架构说明](docs/architecture.md)与[发布验收清单](docs/release-checklist.md)。

## 如何参与迭代？

- **提交实际镜头的反馈。** Issue 标题可用 `[镜头反馈] 缓慢推近 / 模型 ID / 5 秒`。正文建议包含脱敏提示词或 brief、风险级别、时长、比例、分辨率、音频模式、模型 ID 和地域、预期与实际表现，以及可公开的样片或问题时间码。注明是本地路由、模拟测试还是真实厂商任务。
- **提交改动。** 说清楚要改的最小行为和复现步骤；遵循 [AGENTS.md](AGENTS.md)，为行为变化补本地回归测试，同步中英文 README 和受影响的 Skill 或厂商文档。执行 `python -m unittest discover -s tests -v`；默认测试不需要真实凭证，也不发起计费请求。
- **只分享可以公开的内容。** 在提交 Issue 或 PR 前，移除 API Key、带签名的结果链接、保密 brief 和未经许可的客户素材。

## 边界

- 当前是本地、逐镜的**文生视频**工作流。MVP 不上传参考图或参考视频，不提供 Web 界面、时间线剪辑和整片导出。
- 路由只从符合条件且有已知价格的候选中推荐估算成本最低的一项。风险级别决定建议如何试生成，不改变价格排序。目录不证明画质或风格上的优劣，未评测的模型标为 `not_evaluated`。
- CLI 不在线查询账户的模型权限。地域、模型 ID、输入限制、计费和输出表现需要在对应账户上验证；本地测试不等于真实厂商验收。

## 许可证

ShotRoute 的代码、Skill 和项目文档采用 [MIT 许可证](LICENSE)。第三方厂商服务、模型和商标仍适用各自的条款；本许可证不授予用户提供的素材的使用权。
