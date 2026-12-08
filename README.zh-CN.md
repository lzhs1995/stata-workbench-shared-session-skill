<div align="center">

<img src="media/icon.png" alt="操作 skill 图标：带勾号的指南页" width="96">

# Stata Workbench Shared Session — 操作 skill

**让 agent 在你已有的 Stata Workbench Shared Session 里运行 Stata：你和 agent 共用同一个可见的会话，每次运行都留下回执。**

[![Skill and receipt controls](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-39744b)](LICENSE)
[![Runtime v0.1.3-rc.7.45 pre-release](https://img.shields.io/badge/runtime-v0.1.3--rc.7.45_pre--release-555)](https://github.com/lzhs1995/stata-workbench-shared-session/releases/tag/v0.1.3-rc.7.45)

[English](README.md) | 简体中文 | [繁體中文](README.zh-TW.md)

[观看演示](#demo) · [功能](#功能) · [架构](#架构) · [安装 skill](#install) · [限制](#boundaries) · [检查](#checks) · [相关项目](#相关项目)

<img src="assets/hero.svg" alt="示意图：VS Code 编辑器中的使用者，与通过 tools/shared_stata.py --file 提交的 Agent，逐一向同一个可见的 Stata Terminal 发出请求；成功运行留下 runtime-execution.do、run.log 与 result.json，由 scripts/rc745_receipt_check.py 离线核对" width="900">

</div>

给 agent 用的操作 skill：agent 在用户已有的
[Stata Workbench Shared Session](https://github.com/lzhs1995/stata-workbench-shared-session)
里运行 Stata，人和 agent 共用同一个可见的 Stata 会话。

本版对应 runtime **v0.1.3-rc.7.45**（pre-release）。版本锁定值、平台结果和 agent 路线写在
`runtime-compatibility.json` 里；CI 用这个 tag 的 runtime checkout 检查 skill。skill 本身的版本
是同一文件里的 `0.1.0-dev.8`；本仓库最新的 GitHub pre-release `v0.1.0-dev.5` 比它旧。

从 [SKILL.md](skills/stata-workbench-shared-session/SKILL.md) 开始读。它按使用顺序排列：
runtime 是什么、谁来运行代码、macOS 和 Windows 上的三分钟上手、客户端的全部选项、Stop、
回执和退出码、故障排查、已知限制和平台说明。references 讲分阶段工作、回执、保留作者的
`.do` 文件、存储、导出、重跑和桌面恢复。SKILL.md 只有英文版，内容以它为准。

agent 先看 [AGENTS.md](AGENTS.md)：哪类任务读哪个文件。

## 项目导览

| 仓库 | 角色 |
| --- | --- |
| [Shared Session](https://github.com/lzhs1995/stata-workbench-shared-session) | 现役运行环境与版本发布 |
| [Operating skill](https://github.com/lzhs1995/stata-workbench-shared-session-skill) | 独立版本的 agent 操作指南与运行环境兼容检查 |
| [Next](https://github.com/lzhs1995/stata-workbench-next) | 使用独立配置与端口的开发预览版 |

三个仓库各自维护版本。请按兼容记录选用运行环境与操作 skill；Next 是独立预览版，
不会取代现有的研究会话。

<a id="demo"></a>

<a href="https://www.youtube.com/watch?v=A7YuiUoPKx4"><img src="https://i.ytimg.com/vi/A7YuiUoPKx4/maxresdefault.jpg" alt="观看 Agent 使用共享会话 skill" width="560"></a>
<br><sub>Stata 共享会话实测：Codex 回执、退出码与 Stop 恢复（1:30）· 英文 / 繁体中文字幕 · 合成数据</sub>

[观看 Agent 使用共享会话 skill](https://www.youtube.com/watch?v=A7YuiUoPKx4)，对 Stata 已载入的数据运行 do 文件、读取执行回执，再停止第二项任务。

## 功能

![三张 VS Code 原始录屏截图展示四个分数、运行中的循环和停止通知；下方分别摘录日志与离线检查结果。](assets/features.png)

*图 1. 三张截图均裁自[公开演示](https://www.youtube.com/watch?v=A7YuiUoPKx4)所用的原始 VS Code 录屏，时间为原片时间。四个分数均为合成数据（synthetic data）。截图下方的文字来自检查分数那次运行的日志和离线核验记录。*

<a id="1-把保存好的-do-文件交给已打开的会话"></a>

### 1. 在 Stata Terminal 读取四个分数

00:26.008，终端显示 `setup-film.do` 的返回码为 0，并列出 2、4、6、8。随后，agent 把 `inspect.do` 送入同一会话。`run.log` 记录了 `N=4 mean=5`，这行输出保存在 `evidence/execution-excerpts.json` 中。

<a id="2-从运行日志读取结果"></a>

### 2. 观察第二个任务的运行过程

00:39.082，终端显示已有一个分数被改动。第二个任务进入循环，打印 `DEMO_LOOP_STARTED`。操作者可先根据输出确认正在执行的任务，再按 Stop。

<a id="3-离线核对实际执行的文件"></a>

### 3. 读取停止通知和会话状态

00:50.012，Workbench 通知已停止请求，并说明若运行前存在检查点则已恢复；状态栏显示 `Stata: IDLE`。另列的 `evidence/offline-check.json` 摘录对应**较早检查分数的那次运行**：日志哈希与实际执行的文件字节均匹配，检查结果为 `PASS`。[回执说明](skills/stata-workbench-shared-session/references/receipts-rc745.md)

## 架构

![技能安装器、负责将 do 文件送入既有 Stata 会话的配套扩展，以及读取回执的离线检查程序](assets/architecture.png)

*图 2. 锁定版本的安装、执行与离线核验。实线表示请求或操作，虚线表示读取或返回结果。*

- **安装操作指南。** `scripts/install.py` 读取 `runtime-compatibility.json`，预演 Claude、Codex 和 `.agents` 的技能入口变更。应用计划时，安装器把指南和检查程序复制到版本目录。配套扩展和有许可的 Stata 需另外安装。
- **在已有会话中执行。** 配套运行时提供 `tools/shared_stata.py`。确认目标窗口和后端就绪后，客户端最多向该窗口的本机回环接口发送一次 `POST /run-command`。预检失败时可能一次也没发送；执行结果不明时不会自动重发。[锁定版本的客户端](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L160)
- **核对回执。** `scripts/rc745_receipt_check.py` 比对 `wire-request.json`、`response.json`、`result.json` 与 `run.log`。若文件模式留下源码证据，还将 `runtime-execution.do` 的哈希和字节数与 `execution-source.json` 对照。通过代表执行记录与身份核对一致。统计结果仍须由分析者解读。[检查程序](scripts/rc745_receipt_check.py)

<a id="install"></a>

## 安装 skill

**交给 agent**

> 请读 https://github.com/lzhs1995/stata-workbench-shared-session-skill 的 AGENTS.md，先以预览模式运行安装器，把打算改动的 skill 路径给我看，确认前不要应用。

安装与 runtime 分开：它不会更新 Workbench、重启 backend，也不会联系别的 agent。

```sh
python3 -B scripts/install.py --prefix /absolute/skill-storage
# 先看它打算做的改动，再执行：
python3 -B scripts/install.py --prefix /absolute/skill-storage --apply
```

安装器把 skill 和回执检查脚本复制到 `<prefix>/<skillVersion>/`，再把 Claude、Codex 和
`.agents` 的 skill 路径指向它。原有路径保留为带时间戳的备份；已有的版本目录永远不会被覆盖。

<a id="boundaries"></a>

## 限制

- skill 不包含 runtime，只能在用户已在运行的 Stata Workbench Shared Session 里使用。
- 平台结果指 `runtime-compatibility.json` 锁定的 runtime：macOS arm64 与 Windows 11 x64 用发布的 VSIX 测过；macOS Intel 与 Windows Server 2022 只有 CI；Windows 10、Windows on ARM 与 Linux 未验证。
- 安装器的合成测试在 Ubuntu 与 macOS CI 上运行；Windows 上的安装不在 CI 范围内。
- 目前的 agent 检查是阅读测试：Claude Code 子 agent 与 Codex 会话阅读 SKILL.md 0.1.0-dev.7 后，在 10 题操作测验中得 19/20 与 17/20（及格线 16，安全题不得零分）。各 agent 产品通过已安装路径的实际运行，以及 Claude Code、Codex 以外的 agent，都还没检查。
- 第一次运行前，先读 [AGENTS.md](AGENTS.md) 的「Before you run anything」一节。

<a id="checks"></a>

## 检查

```sh
python3 -B -m unittest discover -s tests
# 有锁定 tag 的 runtime checkout 时：
STATA_WORKBENCH_RUNTIME=/abs/runtime python3 -B -m unittest discover -s tests
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/runtime
# 再用发布的 VSIX 核对它的锁定值：
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/runtime --vsix /abs/stata-workbench-shared-session-0.1.3-rc.7.45.vsix
```

以下情况 `runtime_contract_check.py` 判失败：SKILL.md、references、任一 README 或 AGENTS.md
提到了锁定 runtime 没有的客户端选项或 `stata-workbench.*` 命令；锁定值与 checkout 不一致（版本、
tag、bundle、客户端常量，runtime 目录是 git checkout 时还有 tag 对应的提交）；什么都没检查到。
`vsixSha256` 只和 `--vsix` 给出的文件比对。没能比对的锁定值列在 `notChecked` 里。

不加 `--vsix`、且 runtime 目录是 git checkout 时，检查通过的 JSON 包含以下字段（节选）：

```json
{
  "verdict": "PASS",
  "pins": {
    "versionMatchesPackage": true,
    "tagMatchesVersion": true,
    "bundleSha256MatchesCheckout": true,
    "clientPinsMatch": true,
    "commitMatchesCheckout": true
  },
  "notChecked": [
    "runtime.vsixSha256"
  ]
}
```

完整输出还会列出检查的选项数、命令数和读过的每个 Markdown 文件，结尾是 `"problems": []`。有 runtime checkout 时，单元测试结尾为 `Ran 38 tests` 和 `OK`。

本仓库只有操作指南、离线检查器和合成测试。不要加入研究数据、回执、私人备份或凭据。

## 相关项目

![图 3. 本技能指定配套的 Shared Session 运行时，由运行时调用 Stata 后端。下方列出同系列的 Next 和独立项目 Stata-AI-Skill。](assets/related-projects.png)

核查于台北时间 2026-12-08 19:14。GitHub 将本技能及下列四个项目均标为非 fork。表中 GitHub 标为 `AGPL-3.0` 的三个项目，其软件包清单均注明 `AGPL-3.0-or-later`。

### Workbench 系列

| 项目与源码 | 与本技能的关系 | 星标 | GitHub SPDX | `main` 最近提交（UTC） |
| --- | --- | ---: | --- | --- |
| [lzhs1995/stata-workbench-shared-session](https://github.com/lzhs1995/stata-workbench-shared-session) | 配套扩展。其客户端把 do 文件送入 VS Code 已打开的可见会话。本技能指定 `v0.1.3-rc.7.45`。 | 1 | `AGPL-3.0` | [2026-12-07 22:50:17](https://github.com/lzhs1995/stata-workbench-shared-session/commit/634ae2b41f6383264c45aa1cd93444f05e4678ad) |
| [lzhs1995/stata-workbench-next](https://github.com/lzhs1995/stata-workbench-next) | 同系列的开发预览版，使用独立扩展 ID 并单独发布。 | 0 | `AGPL-3.0` | [2026-12-07 04:16:34](https://github.com/lzhs1995/stata-workbench-next/commit/3928dd01432f9be4289ca3bab43bf8b7e870e7df) |

[兼容版本](runtime-compatibility.json) · [单次提交](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L195) · [扩展身份](https://github.com/lzhs1995/stata-workbench-next/blob/3928dd01432f9be4289ca3bab43bf8b7e870e7df/package.json#L2-L8)

### 外部项目

| 项目与源码 | 与本技能的关系 | 星标 | GitHub SPDX | `main` 最近提交（UTC） |
| --- | --- | ---: | --- | --- |
| [ZihaoVistonWang/Stata-AI-Skill](https://github.com/ZihaoVistonWang/Stata-AI-Skill) | 直接对照。两个项目都让 agent 调用 Stata。该项目的 Rust 服务通过本机回环接口接收 `POST /execute`，默认端口为 19522。 | 4 | `MIT` | [2026-08-20 13:00:38](https://github.com/ZihaoVistonWang/Stata-AI-Skill/commit/8ed19243fbb4864b6177b5a855de14fda55771c7) |
| [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) | 经配套扩展使用的间接依赖。指定运行时使用 `mcp-stata==1.26.1`。上游 `main` 声明版本为 3.3.0，并提供 MCP 服务命令行入口。 | 92 | `AGPL-3.0` | [2026-05-11 08:17:45](https://github.com/tmonk/mcp-stata/commit/a2f9c4abc2c7662e73684f8cf954895c6806ea27) |

[执行端点](https://github.com/ZihaoVistonWang/Stata-AI-Skill/blob/8ed19243fbb4864b6177b5a855de14fda55771c7/src/main.rs#L927) · [服务入口](https://github.com/tmonk/mcp-stata/blob/a2f9c4abc2c7662e73684f8cf954895c6806ea27/pyproject.toml#L55) · [运行时约束](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/examples/platform-acceptance/service-constraints.txt#L29-L30)

本节比较未复制这两个外部项目的代码。

### 作者的其他项目

- [clauder-rstudio-workbench](https://github.com/lzhs1995/clauder-rstudio-workbench)：RStudio agent 工作台，含 ClaudeR 连接、compareGroups 表格与成对 CMAverse 中介分析。
- [mplus-methods-notes](https://github.com/lzhs1995/mplus-methods-notes)：Mplus 教学笔记与合成示例。
- [thesis-refiner](https://github.com/lzhs1995/thesis-refiner)：以证据追溯精炼论文，用 NotebookLM 审阅冻结的 PDF 并在本地核验。

[MIT 许可](LICENSE)
