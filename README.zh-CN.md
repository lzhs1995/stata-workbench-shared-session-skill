<div align="center">

<img src="media/icon.png" alt="操作 skill 图标：带勾号的指南页" width="96">

# Stata Workbench Shared Session — 操作 skill

**让 agent 在你已有的 Stata Workbench Shared Session 里运行 Stata：你和 agent 共用同一个可见的会话，每次运行都留下回执。**

[![Skill and receipt controls](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-39744b)](LICENSE)
[![Runtime v0.2.1](https://img.shields.io/badge/runtime-v0.2.1-39744b)](https://github.com/lzhs1995/stata-workbench-shared-session/releases/tag/v0.2.1)

[English](README.md) | 简体中文 | [繁體中文](README.zh-TW.md)

[观看演示](#demo) · [功能](#功能) · [架构](#架构) · [安装与验证](#install) · [限制](#boundaries) · [相关项目](#相关项目) · [更新日志](#更新日志) · [引用](#引用) · [Star 历史](#star-历史)

<img src="assets/hero.svg" alt="示意图：runtime v0.2.1 与 skill 0.1.0-dev.10 的日常路线。使用者在普通 VS Code 窗口用 Cmd/Ctrl+Shift+D 运行 .do 文件、用 Cmd/Ctrl+Shift+C 打开 Stata Terminal，基线回归留在内存；Claude Code、Codex、Gemini、Copilot、OpenCode 通过 tools/workbench_agent.py（sessions、status、run 或 propose-edit、reconcile 或 continue）经本地 127.0.0.1 桥接与 Bearer 认证进入同一队列；使用者在同一个可见 Stata Terminal 看实时输出，可按 Stop（STOPPED_NO_RETRY），对差异提案（只写文件、不运行）选择接受或拒绝，每次运行都留下本地工作流回执" width="900">

</div>

本版 **0.1.0-dev.10**（[预发布](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases/tag/v0.1.0-dev.10)）配套普通窗口
**Shared Session [v0.2.1](https://github.com/lzhs1995/stata-workbench-shared-session/releases/tag/v0.2.1)**。
[runtime-compatibility.json](runtime-compatibility.json) 锁定发布 tag、commit 和 bundle/VSIX SHA，
并列出已审的验收证据。dev.10 打包的 SKILL.md 仍沿用发布前的「0.2.1 candidate / pending」措辞；
两者不一致时以兼容记录为准。

> **双工具兼容 · 零犹豫四级 Stata 路由顾问（`scripts/stata_route_advisor.py`，零收录任何外部闭源二进制）：** 启动任何 Stata 引擎前，AI Agent 先运行纯标准库静态路由顾问（`dispatch=false`）：将 `.dta`（`117–121`）二进制头与哈希核验分流至 **`TIER_0`**（Python 零引擎）；将隔离沙盒根下 `< 10` 条无副作用只读原生 GUI 快查（单次 `< 30,000 ms`、`< 262,144` UTF-8 字节、零写盘）分流至 **`TIER_1`**（本机已安装 `mhjung0822/stata-mcp 0.15.0` 时启用，须遵守[六条轻模式护栏](skills/stata-workbench-shared-session/references/mhjung-light-mode-guardrails.md)，未安装自动回退 `TIER_2`）；将写盘/导图、`putdocx`、`log close`、`>= 262,144 B` 或 `>= 30,000 ms`、多 `frame` 合并、`estimates` 模型链、`Stop` 状态还原与 `propose-edit` 只写 Diff 审阅分流至 **`TIER_2`**（**Stata Workbench Shared Session**）；将冻结无头批处理、`set sortseed`、`set maxvar >= 3000` 与 R/Mplus 管线分流至 **`TIER_3`**（详见[跨调查实证分流案例](skills/stata-workbench-shared-session/references/empirical-routing-cases.md)与[三大纵向调查四级路由实证基准报告](docs/EMPIRICAL-ROUTING-BENCHMARK-2026-12.md)）。

先读 [中文 agent 入口](AGENTS.zh-CN.md)、[SKILL.md](skills/stata-workbench-shared-session/SKILL.md)
和[双平台例子](skills/stata-workbench-shared-session/references/daily-workflow.md)。
通过 `code --locate-extension lzhs1995.stata-workbench-shared-session` 发现已安装扩展的
`tools/workbench_agent.py`；不用 checkout/旧客户端替代。用户手动启动预期普通窗口，
默认不自动启动 Stata；最多两会话，同 profile 两窗口也计入，每会话串行。

七命令为 sessions/status/run/stop/propose-edit/reconcile/continue。明确选择 sessionId，
保留原 workflow/回执；未知执行不重试。dirty/version/SHA/diff 人工 Accept 只写文件，
Stop 或 Accept 后不自动运行；continue 必须是新用户意图且明确选择已保存的阶段文件。
[双语 host 规则](skills/stata-workbench-shared-session/references/host-entry.md) 适用于
shell agent；五个 host 只做过只读检查（见[限制](#boundaries)），也不声称安装原生钩子。


技能版本 0.1.0-dev.10 面向 0.2.1 Stop 绑定修复，验收记录见[限制](#boundaries)。正常查询与修改命令见 [操作指南](skills/stata-workbench-shared-session/SKILL.md)。

精确版本身份以 runtime-compatibility.json 为准；dev.9/0.2.0 的 Stop 双 ID 缺陷保留为历史，旧验收不自动转给本版。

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

00:50.012，Workbench 通知已停止请求，并说明若运行前存在检查点则已恢复；状态栏显示 `Stata: IDLE`。另列的 `evidence/offline-check.json` 摘录对应**较早检查分数的那次运行**：日志哈希与实际执行的文件字节均匹配，检查结果为 `PASS`。[回执说明](archive/rc745/references/receipts-rc745.md)

## 架构

![技能安装器、负责将 do 文件送入既有 Stata 会话的配套扩展，以及读取回执的离线检查程序](assets/architecture.png)

*图 2. 锁定版本的安装、执行与离线核验。实线表示请求或操作，虚线表示读取或返回结果。*

图 2 与下列说明为历史 rc.7.45 路线。0.2.1 路线改用已安装扩展的 `tools/workbench_agent.py` 代替 `tools/shared_stata.py`，rc.7.45 checker 不随当前 skill 安装；见 [SKILL.md](skills/stata-workbench-shared-session/SKILL.md) 与 [rc.7.45 记录](archive/rc745/README.md)。

- **安装操作指南。** `scripts/install.py` 读取 `runtime-compatibility.json`，预演 Claude、Codex 和 `.agents` 的技能入口变更。应用计划时，安装器把指南和检查程序复制到版本目录。配套扩展和有许可的 Stata 需另外安装。
- **在已有会话中执行。** 配套运行时提供 `tools/shared_stata.py`。确认目标窗口和后端就绪后，客户端最多向该窗口的本机回环接口发送一次 `POST /run-command`。预检失败时可能一次也没发送；执行结果不明时不会自动重发。[锁定版本的客户端](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L160)
- **核对回执。** `scripts/rc745_receipt_check.py` 比对 `wire-request.json`、`response.json`、`result.json` 与 `run.log`。若文件模式留下源码证据，还将 `runtime-execution.do` 的哈希和字节数与 `execution-source.json` 对照。通过代表执行记录与身份核对一致。统计结果仍须由分析者解读。[检查程序](scripts/rc745_receipt_check.py)

<a id="install"></a>

## 安装与验证

**交给 agent**

> 请读 https://github.com/lzhs1995/stata-workbench-shared-session-skill 的 AGENTS.md，先以预览模式运行安装器，把打算改动的 skill 路径给我看，确认前不要应用。

```sh
python3 -B scripts/install.py --prefix /absolute/skill-storage
python3 -B -m unittest discover -s tests -p 'test_daily_*.py' -v
python3 -B -m unittest discover -s tests -p 'test_install.py' -v
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/candidate --guide-only
```

安装器默认只列计划。dev.10 的兼容记录已锁定，明确要求安装时加 `--apply`；记录仍为 pending 时，
`--apply` 在任何写入前拒绝。安装器只验证兼容记录结构，不证明本地 runtime 或实际平台验收。
当前 skill 自带兼容记录和校验器，已有版本不覆盖，原路由备份置于技能扫描目录之外。
不触碰扩展、研究会话或 licensed runtime。guide-only 只验证文档接口；最终核对必须用
完整 pins、相同 checkout 和 `--vsix` 指定的已审查 VSIX，见 [英文说明](README.md#checks-and-final-pinning)。

<a id="boundaries"></a>

## 限制

- skill 不包含 runtime，只能在用户已在运行的 Stata Workbench Shared Session 里使用。
- 0.2.1 的验收记录在 `runtime-compatibility.json`。macOS 上由人与 agent 共用同一会话完成四个场景：共享内存、Stop 后继续、diff 提案、关闭一个窗口而另一个窗口保留会话。Windows 通过部署、skill 测试和双窗口实测。Codex、Claude Code、Gemini（Antigravity）、OpenCode、Copilot 各自只经已安装客户端运行了只读的 `sessions` 与 `status`。[rc.7.45 记录](archive/rc745/README.md) 的平台结果不适用于 0.2.1。
- 安装器的合成测试在 Ubuntu 与 macOS CI 上运行；Windows 上的安装不在 CI 范围内。
- 此前的阅读测试：Claude Code 子 agent 与 Codex 会话阅读 SKILL.md 0.1.0-dev.7 后，在 10 题操作测验中得 19/20 与 17/20（及格线 16，安全题不得零分）。五个 agent 产品各自发起的运行、Stop 或修改提案尚未单独检查。
- 第一次运行前，先读 [中文 agent 入口](AGENTS.zh-CN.md)。

[旧 rc.7.45 指南](archive/rc745/README.md) 和旧 checker 仅供历史证据，未随当前 skill 安装；
旧平台/阅读测试不是 0.2.1 验收。仓库不得加入研究数据、日志、私密回执、凭据或本机身份。

<img src="assets/hero-rc745.svg" alt="示意图：VS Code 编辑器中的使用者，与通过 tools/shared_stata.py --file 提交的 Agent，逐一向同一个可见的 Stata Terminal 发出请求；成功运行留下 runtime-execution.do、run.log 与 result.json，由 scripts/rc745_receipt_check.py 离线核对" width="900">
<br><sub>示意图为历史 rc.7.45 路线：agent 用 shared_stata.py 提交已保存的 do 文件，离线 checker 核对回执。0.2.1 改用已安装扩展的 tools/workbench_agent.py，见 SKILL.md。</sub>

## 相关项目

![图 3. 本技能指定配套的 Shared Session 运行时，由运行时调用 Stata 后端。下方列出同系列的 Next 和独立项目 Stata-AI-Skill。](assets/related-projects.png)

核查于台北时间 2026-12-08 19:14。GitHub 将本技能及下列四个项目均标为非 fork。表中 GitHub 标为 `AGPL-3.0` 的三个项目，其软件包清单均注明 `AGPL-3.0-or-later`。

### Workbench 系列

| 项目与源码 | 与本技能的关系 | 星标 | GitHub SPDX | `main` 最近提交（UTC） |
| --- | --- | ---: | --- | --- |
| [lzhs1995/stata-workbench-shared-session](https://github.com/lzhs1995/stata-workbench-shared-session) | 配套扩展。其客户端把 do 文件送入 VS Code 已打开的可见会话。skill 0.1.0-dev.10 面向 runtime 0.2.1（见[兼容记录](runtime-compatibility.json)），旧 `v0.1.3-rc.7.45` 锁定已归档。 | 1 | `AGPL-3.0` | [2026-12-07 22:50:17](https://github.com/lzhs1995/stata-workbench-shared-session/commit/634ae2b41f6383264c45aa1cd93444f05e4678ad) |
| [lzhs1995/stata-workbench-next](https://github.com/lzhs1995/stata-workbench-next) | 同系列的开发预览版，使用独立扩展 ID 并单独发布。 | 0 | `AGPL-3.0` | [2026-12-07 04:16:34](https://github.com/lzhs1995/stata-workbench-next/commit/3928dd01432f9be4289ca3bab43bf8b7e870e7df) |

[兼容版本](runtime-compatibility.json) · [单次提交](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L195) · [扩展身份](https://github.com/lzhs1995/stata-workbench-next/blob/3928dd01432f9be4289ca3bab43bf8b7e870e7df/package.json#L2-L8)

### 外部项目

| 项目与源码 | 与本技能的关系 | 星标 | GitHub SPDX | `main` 最近提交（UTC） |
| --- | --- | ---: | --- | --- |
| [ZihaoVistonWang/Stata-AI-Skill](https://github.com/ZihaoVistonWang/Stata-AI-Skill) | 直接对照。两个项目都让 agent 调用 Stata。该项目的 Rust 服务通过本机回环接口接收 `POST /execute`，默认端口为 19522。 | 4 | `MIT` | [2026-08-20 13:00:38](https://github.com/ZihaoVistonWang/Stata-AI-Skill/commit/8ed19243fbb4864b6177b5a855de14fda55771c7) |
| [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) | 经配套扩展使用的间接依赖。指定运行时使用 `mcp-stata==1.26.1`。上游 `main` 声明版本为 3.3.0，并提供 MCP 服务命令行入口。 | 92 | `AGPL-3.0` | [2026-05-11 08:17:45](https://github.com/tmonk/mcp-stata/commit/a2f9c4abc2c7662e73684f8cf954895c6806ea27) |

[执行端点](https://github.com/ZihaoVistonWang/Stata-AI-Skill/blob/8ed19243fbb4864b6177b5a855de14fda55771c7/src/main.rs#L927) · [服务入口](https://github.com/tmonk/mcp-stata/blob/a2f9c4abc2c7662e73684f8cf954895c6806ea27/pyproject.toml#L55) · [运行时约束](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/examples/platform-acceptance/service-constraints.txt#L29-L30)

本次更新未复制这两个外部项目的代码。

### 作者的其他项目

- [clauder-rstudio-workbench](https://github.com/lzhs1995/clauder-rstudio-workbench)：RStudio agent 工作台，含 ClaudeR 连接、compareGroups 表格与成对 CMAverse 中介分析。
- [mplus-methods-notes](https://github.com/lzhs1995/mplus-methods-notes)：Mplus 教学笔记与合成示例。
- [thesis-refiner](https://github.com/lzhs1995/thesis-refiner)：以证据追溯精炼论文，用 NotebookLM 审阅冻结的 PDF 并在本地核验。

## 更新日志

| 版本 | 改动 | 发布日期 |
| --- | --- | --- |
| [0.1.0-dev.10](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases/tag/v0.1.0-dev.10)（预发布） | 经复核的 dev.10 操作技能，配套 Stata Workbench Shared Session v0.2.1（请求与终端 run ID 分离、精确服务目标校验与单次派发 Stop 绑定）。 | 2026-12-09 |
| [0.1.0-dev.5](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases/tag/v0.1.0-dev.5)（预发布） | 复合实证结果键、精确声明单元格核验与缓存后处理边界。 | 2026-09-27 |

完整记录见 [CHANGELOG.md](CHANGELOG.md)（英文）与 [Releases](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases)。

## 引用

如果 Stata Workbench Shared Session Skill 对已发表的研究有帮助，请引用：

```text
Lu, R. (2026). Stata Workbench Shared Session Skill (Version 0.1.0-dev.10) [Computer software]. https://github.com/lzhs1995/stata-workbench-shared-session-skill
```

```bibtex
@software{Lu_Stata_Workbench_Shared_2026,
author = {Lu, Ruipeng},
license = {MIT},
month = dec,
title = {{Stata Workbench Shared Session Skill}},
url = {https://github.com/lzhs1995/stata-workbench-shared-session-skill},
version = {0.1.0-dev.10},
year = {2026}
}
```

GitHub 仓库侧栏的「Cite this repository」按钮会根据 [CITATION.cff](CITATION.cff) 给出相同的 APA 与 BibTeX 条目。

## Star 历史

[![Star History Chart](https://api.star-history.com/svg?repos=lzhs1995/stata-workbench-shared-session-skill&type=Date)](https://star-history.com/#lzhs1995/stata-workbench-shared-session-skill&Date)

[MIT 许可](LICENSE)
