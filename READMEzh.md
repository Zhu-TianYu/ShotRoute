# ShotRoute（镜择）

面向 Codex 的本地优先 Skill + CLI：将创意拆成分镜，评估单镜头生成风险，参考官方价格推荐经济型模型，并把生成结果保存到本地。

**English:** [README.md](README.md)

## MVP 范围

- 逐镜规划和生成；整片剪辑合成暂不包含。
- Codex Skills：`storyboard-video` 与 `shot-cost-router`。
- 厂商：阿里云百炼 Wan/HappyWan，BytePlus ModelArk Seedance。
- 用户自带各厂商 API Key。路由只生成建议，不会自行提交收费任务。
- 当前接入文生视频；参考图像和参考视频上传留待后续。

## 安装 CLI

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
shotroute --help
```

提交生成前，在当前 shell 设置厂商变量，名称见 [.env.example](.env.example)。CLI 不会自动读取 `.env` 文件。

## 示例流程

```powershell
shotroute init "对决分镜"
shotroute shot add .\对决分镜 --id shot-01 --duration 5 --description "镜头缓慢推近，人物表情逐渐变得严肃。"
shotroute models --provider alibaba
shotroute shot route .\对决分镜 shot-01 --risk medium --duration 5 --resolution 720P --currency CNY
shotroute shot submit .\对决分镜 shot-01
shotroute shot wait .\对决分镜 shot-01
```

跨币种比较时，必须显式传入当前汇率，例如 `--fx-usd-to-cny 7.2` 或 `--fx-cny-to-usd 0.139`。价格只是按厂商公开价目计算的单次估算，会受账户区域、模型、分辨率和输入模式影响；画质证据单独记录，没有内部镜头测试的模型会标记为未评测。

## Codex Skills

- [分镜规划 Skill](skills/storyboard-video/SKILL.md)
- [镜头成本路由 Skill](skills/shot-cost-router/SKILL.md)
- [发布验收清单](docs/release-checklist.md)

可导入的 Skill 文件夹位于 `skills/`。运行 `scripts/install-codex-skills.ps1` 可复制到当前用户的 Codex Skill 目录；运行 `scripts/package-skills.ps1` 可生成 `dist/shotroute-codex-skills.zip`。安装后刷新或重启 Codex。

## 检查与文档

- [厂商 API 契约](docs/provider-api-contracts.md)
- 运行本地检查：`python -m unittest discover -s tests -v`
- 查看厂商配置：`shotroute provider-status`
