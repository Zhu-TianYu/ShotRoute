# ShotRoute

[English](README.md)

**把 AI 视频拆成可以逐镜验证的方案，在花钱生成之前看清风险和单次成本。** ShotRoute 由两个 Codex Skill 和一个本地 Python CLI 组成。你可以从一句创意开始，得到可编辑的镜头记录，再决定哪些镜头值得用自己的厂商账户生成。

## 它解决什么问题？

- **创意不等于可执行的分镜。** 把「拍一段有氛围的短片」拆成有主动作、镜头运动、时长、连续性和声音要求的镜头。
- **高难镜头容易反复烧预算。** 先评估生成风险：低风险镜头可以尝试兼容的经济档候选，中风险先做短测，高风险先拆动作再试代表性片段。
- **价格不等于画质。** 用有出处的单次价格筛选候选，不把报价当成质量证据，也不把某种风格与特定模型强行绑定。
- **换模型或重试后，很难找回当时的设置。** 在 `project.json` 中保留每个镜头的路由建议、各次生成记录、任务 ID 和本地成品路径。

## 两个 Skill 能做什么？

| Skill | 你提供什么 | 它交付什么 |
| --- | --- | --- |
| [`storyboard-video`](skills/storyboard-video/SKILL.md) | 创意 brief：总时长、比例、风格、对白或声音、连续性要求 | 可编辑的分镜方案，包含镜头目的、主体、动作、构图、运镜、时长、连续性和声音要求；建立本地镜头记录，并把每个镜头交给路由 Skill。 |
| [`shot-cost-router`](skills/shot-cost-router/SKILL.md) | 单个镜头的描述和生成约束 | 低/中/高风险评估、能查到价格的兼容模型建议、单次成本估算及其依据、试生成策略；不提交任务。 |

有整段创意时先用第一个；已有分镜，只想评估其中一镜时可以单独用第二个。不使用 Codex 也可以直接运行 CLI。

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

### 2. 安装 Codex Skills（只用 CLI 可跳过）

Windows 用户在仓库根目录运行：

```powershell
.\scripts\install-codex-skills.ps1
```

脚本会把两个 Skill 文件夹复制到 `%USERPROFILE%\.agents\skills`。macOS / Linux 用户可以手动复制：

```bash
mkdir -p "$HOME/.agents/skills"
cp -R skills/storyboard-video skills/shot-cost-router "$HOME/.agents/skills/"
```

安装后，新开一个 Codex 会话，并确保其终端可以运行 `shotroute`。如果只想分发 Skill，在 PowerShell 中运行 `./scripts/package-skills.ps1`，会生成 `dist/shotroute-codex-skills.zip`；这个 ZIP 不包含 CLI 安装。

## 快速开始：没有 API Key 也能做分镜和路由

### 在 Codex 中使用

```text
请使用 $storyboard-video 和 $shot-cost-router，规划一段 15 秒、16:9 的短片：
一位旅客在站台等车，看到末班车的车灯靠近后站了起来。
请创建本地镜头记录，列出镜头 ID、时长、运镜和连续性要求，
并给出各镜的风险、推荐模型和可查到的单次成本。到分镜和路由为止，不提交生成。
```

### 在终端中使用

选择一个没有非空 `bus-stop-demo` 目录的位置，运行以下命令一次：

```powershell
shotroute init "Bus stop demo"
shotroute shot add ./bus-stop-demo --id shot-01 --duration 5 --description "镜头缓慢推近，一位旅客察觉画外的灯光，抬头看过去。"
shotroute shot route ./bus-stop-demo shot-01 --risk medium --duration 5 --resolution 720P --ratio 16:9 --audio any --currency CNY
shotroute shot show ./bus-stop-demo shot-01
```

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
创意 brief → storyboard-video → 可编辑的镜头记录
           → shot-cost-router + 本地模型目录 → 保存推荐
           → 显式提交 → 厂商任务 → 轮询 → 本地 MP4
```

| 路径 | 职责 |
| --- | --- |
| [`skills/`](skills/) | 两个可分发 Codex Skill 的源文件 |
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

仓库目前没有 `LICENSE` 文件，也未声明开源许可证。请勿套用参考项目的许可条款；如需复用、再分发或纳入其他项目，请先联系维护者确认授权。
