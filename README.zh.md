# ShotRoute

[English](README.md)

**把 AI 视频拆成可以逐镜验证的方案，在花钱生成之前看清风险和单次成本。** ShotRoute 由一个 Agent Skill 和一个本地 Python CLI 组成。你可以从一句创意开始，得到可编辑的镜头记录，再决定哪些镜头值得用自己的厂商账户生成。

## 它解决什么问题？

- **创意不等于可执行的分镜。** 把「拍一段有氛围的短片」拆成有主动作、镜头运动、时长、连续性和声音要求的镜头。
- **高难镜头容易反复烧预算。** 先评估生成风险：低风险镜头可以尝试兼容的经济档候选，中风险先做短测，高风险先拆动作再试代表性片段。
- **价格不等于画质。** 用有出处的单次价格筛选候选，不把报价当成质量证据，也不把某种风格与特定模型强行绑定。
- **换模型或重试后，很难找回当时的设置。** 在 `project.json` 中保留每个镜头的路由建议、各次生成记录、任务 ID 和本地成品路径。

## 一个 Skill，两种用法

只需调用 [ShotRoute Skill](skills/shotroute/SKILL.md)：Codex 用 `$shotroute`，Claude Code 用 `/shotroute`。它会按输入读取所需参考：

| 你手上有什么 | ShotRoute 交付什么 |
| --- | --- |
| 故事、剧本或一句创意 | 固定素材出图提示词、可编辑分镜和逐镜视频提示词，按 [SEALCaM 逐镜写作规则](skills/shotroute/references/storyboard-video.md) 撰写。需要时把风险、模型和单次估价与提示词一起交付。 |
| 已写好的提示词，或有编号的镜头清单 | [逐镜风险评估、推荐模型和估价](skills/shotroute/references/shot-cost-router.md)。已有成稿默认保留原文和镜头边界；只有镜头提纲时可以补写提示词。 |

需要统一人物、场景或道具时，先列固定素材，再给尚未制作的参考图各写一条可直接复制的出图提示词。视频规划仍用三列表格：镜头、可直接复制的提示词、风险难度。镜头列注明传图顺序；视频提示词写清开头状态、动作、段内切镜时点和收尾状态。提示词默认包含对白和相关生成声音，画面没有字幕或屏幕文字；风险列写明等级和具体难点。

独立生成的片段默认用普通参考图统一人物、场景和道具。前一段的收尾与后一段的开头要在各自提示词里写清，动作或画面线索能顺着接下去，不依赖上传首尾帧。需要精确接续同一画面时，可以用选定版本的实际剪辑出点锁定下一段首帧。[连续性与参考图交接说明](skills/shotroute/references/storyboard-video.md#plan-cuts-and-picture-references) 区分后期拼接与在段内生成的切镜；[厂商传图字段](docs/provider-api-contracts.md#picture-inputs-for-manual-handoff--手动交接的图片输入) 同时适用于手动交接和 CLI 带图提交。

## 安装：复制一句话给 Agent

在你想使用 ShotRoute 的项目中打开 **Codex 或 Claude Code**，把下面整段复制到对话里。Agent 会按当前系统执行，你不用选 Windows、Linux 或 macOS 命令，也不用运行安装脚本。

```text
请在当前项目安装 ShotRoute。优先使用本地已有的 ShotRoute 源码；没有的话，从 https://github.com/Zhu-TianYu/ShotRoute 获取。把 skills/shotroute 整个目录（包括 SKILL.md 和 references/）复制到当前项目的 Skill 目录，并把源码根目录的 LICENSE 一起放进去：Codex 用 .agents/skills/shotroute，Claude Code 用 .claude/skills/shotroute。保留已有自定义文件，不改全局配置。如果本机有 Python 3.11 或以上，在当前项目的独立 .venv-shotroute 环境中从同一份源码安装 CLI，并验证其中的 shotroute --help 和 shotroute models；CLI 装不上时先装好 Skill，再告诉我缺什么。检查安装文件，告诉我 Skill 路径、可用的 CLI 路径和调用方式。不要索要 API Key，也不要提交生成任务。
```

装好后，在 Codex 里用 `$shotroute`，在 Claude Code 里用 `/shotroute`。只写分镜和提示词不需要 CLI；本地推荐和估价需要 CLI 或本地模型目录，通过 CLI 提交则需要装好 CLI。如果列表里还没出现 ShotRoute，在同一项目新开一个会话。

## 快速开始：没有 API Key 也能做分镜和路由

### 在 Codex 或 Claude Code 中使用

在 Claude Code 里，把下面示例的 `$shotroute` 换成 `/shotroute`。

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

### 在终端中使用（仅 CLI）

先使用 Agent 报告的 CLI 路径，或激活项目的虚拟环境。选择一个没有非空 `bus-stop-demo` 目录的位置，运行以下命令一次：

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

## 用图片衔接镜头

先添加源镜头和目标镜头。要接上一镜画面，先用 `shot wait` 或 `shot download` 下载选定版本。`s01` 如果有多个已下载版本，用 `--attempt <版本 ID>` 指定，在 `shot show` 里可以查看。切换构图时复用参考图，不锁首帧。

```bash
# 同画面延续：s01 已下载，实际剪辑出点是 2.8 秒。
shotroute shot media ./demo s02 --from-shot s01 --at 2.8

# 切镜：场景图和人物图仅供参考，不锁首帧。
shotroute shot media ./demo s03 --reference-image assets/scene.png --reference-image assets/character.png

shotroute shot show ./demo s03
shotroute shot route ./demo s03
# 确认模型、图片和费用后再提交；这一步可能计费。
shotroute shot submit ./demo s03 --provider alibaba --model wan3.0-video
```

- 抽帧需要 **FFmpeg 在 PATH 上**。`--at` 是实际剪辑出点；只有用到视频物理结尾时才用 `--tail`。如果抽取 `s01` 的图是给切镜**只做参考**，加 `--frame-role reference_image`。接首帧默认 `adaptive`，只用参考图时可单独指定生成画幅。
- `shot media` 按指定顺序替换本镜素材并清除旧路由；`--clear` 只移除关联，不删除文件，也不改历史尝试。相对图片路径从项目目录解析。CLI 可内嵌本地 PNG、JPEG、WebP（单张不超过 10 MB、总量不超过 40 MB，仍需满足厂商限制），也可用 `env:NAME` 引用厂商可访问的图片链接或支持的资产 URI，只保存环境变量名。提示词里的「图 1」「图 2」应与 `shot show` 中参考图的顺序一致。
- 带图路由在本地按适用的图片任务报价比较兼容候选；没有适用报价的候选标为未估价，不套用文生视频价格。带图提交必须同时写明 **`--provider` 和 `--model`**。CLI 会在创建任务前校验图片角色；账户是否开通、图片限制及价格仍需确认。Wan 2.7 R2V 支持首帧加参考图，Wan 3.0 和 Seedance 的这两种模式分开。详见[厂商契约](docs/provider-api-contracts.md#picture-inputs-for-manual-handoff--手动交接的图片输入)。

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
| [`tests/`](tests/)、[`docs/`](docs/) | 本地测试和技术说明 |

更多设计决策和验收步骤见[架构说明](docs/architecture.md)与[发布验收清单](docs/release-checklist.md)。

## 如何参与迭代？

### 通过 GitHub Issue 分享案例

欢迎用 ShotRoute 做带货视频、剧情短片或单镜头试验，并通过 [案例反馈 Issue 模板](https://github.com/Zhu-TianYu/ShotRoute/issues/new?template=case-feedback.md) 分享复盘。只有分镜、提示词或模型推荐，没提交生成，也欢迎反馈。

```text
[案例反馈] 场景或产品类别 / 视频模型 / 时长
```

Issue 正文建议填写：场景或产品类别、厂商与模型 ID（版本如已知）、时长和生成设置、实际用过的脱敏提示词、可公开的成片链接和问题时间码，以及**希望保留的部分**和**希望改进的结果**。请注明是只做了路由、在平台手动提交，还是用 ShotRoute CLI 提交。没有成片时，写下你看到的推荐结果即可。

请不要提交保密 brief、未获授权的客户素材、个人隐私、无法公开的视频、API Key 或带签名的结果链接。品牌名称与商标归各自权利人所有。

### 提交代码改动

说明要改的行为和复现步骤，遵循 [AGENTS.md](AGENTS.md)，为行为变化补本地回归测试，并同步受影响的中英文文档。执行 `python -m unittest discover -s tests -v`；默认测试不需要真实凭证，也不发起计费请求。

## 边界

- 当前是本地、逐镜生成，支持文生视频及部分模型的首帧图、参考图。不接受参考视频，不提供 Web 界面、时间线剪辑和整片导出。
- 路由从符合条件且有适用价格证据的候选中推荐估算成本最低的一项。没有适用报价的候选不会参与价格排序。风险级别决定建议如何试生成，不改变价格排序。目录不证明画质或风格上的优劣，未评测的模型标为 `not_evaluated`。
- CLI 不在线查询账户的模型权限。地域、模型 ID、输入限制、计费和输出表现需要在对应账户上验证；本地测试不等于真实厂商验收。

## 许可证

ShotRoute 的代码、Skill 和项目文档采用 [MIT 许可证](LICENSE)。第三方厂商服务、模型和商标仍适用各自的条款；本许可证不授予用户提供的素材的使用权。
