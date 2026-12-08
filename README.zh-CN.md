<div align="center">

<img src="media/icon.png" alt="操作 skill 图标：带勾号的指南页" width="96">

# Stata Workbench Shared Session — 操作 skill

**让 agent 在你已有的 Stata Workbench Shared Session 里运行 Stata：你和 agent 共用同一个可见的会话，每次运行都留下回执。**

[![Skill and receipt controls](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-39744b)](LICENSE)
![Runtime 0.2.1 candidate pending](https://img.shields.io/badge/runtime-0.2.1_candidate_pending-555)

[English](README.md) | 简体中文 | [繁體中文](README.zh-TW.md)

[观看演示](#demo) · [安装与验证](#install) · [限制](#boundaries)

<img src="assets/hero.svg" alt="示意图：runtime v0.2.1 与 skill 0.1.0-dev.10 的日常路线。使用者在普通 VS Code 窗口用 Cmd/Ctrl+Shift+D 运行 .do 文件、用 Cmd/Ctrl+Shift+C 打开 Stata Terminal，基线回归留在内存；Claude Code、Codex、Gemini、Copilot、OpenCode 通过 tools/workbench_agent.py（sessions、status、run 或 propose-edit、reconcile 或 continue）经本地 127.0.0.1 桥接与 Bearer 认证进入同一队列；使用者在同一个可见 Stata Terminal 看实时输出，可按 Stop（STOPPED_NO_RETRY），对差异提案（只写文件、不运行）选择接受或拒绝，每次运行都留下本地工作流回执" width="900">

</div>

本版 **0.1.0-dev.10** 面向普通窗口 **Shared Session 0.2.1 candidate**。
精确候选 commit 和 bundle/VSIX SHA 已记录于
[runtime-compatibility.json](runtime-compatibility.json)；发布 tag 和 live 兼容验收仍为
**pending**。不是已发布或已完成 live 验收的配对，也不提供未经确认的 0.2.1 下载链接。

先读 [中文 agent 入口](AGENTS.zh-CN.md)、[SKILL.md](skills/stata-workbench-shared-session/SKILL.md)
和[双平台例子](skills/stata-workbench-shared-session/references/daily-workflow.md)。
通过 `code --locate-extension lzhs1995.stata-workbench-shared-session` 发现已安装扩展的
`tools/workbench_agent.py`；不用 checkout/旧客户端替代。用户手动启动预期普通窗口，
默认不自动启动 Stata；最多两会话，同 profile 两窗口也计入，每会话串行。

七命令为 sessions/status/run/stop/propose-edit/reconcile/continue。明确选择 sessionId，
保留原 workflow/回执；未知执行不重试。dirty/version/SHA/diff 人工 Accept 只写文件，
Stop 或 Accept 后不自动运行；continue 必须是新用户意图且明确选择已保存的阶段文件。
[双语 host 规则](skills/stata-workbench-shared-session/references/host-entry.md) 适用于
shell agent；不声称 Codex/Claude/Gemini/OpenCode/Copilot 全部已实测或安装原生钩子。


本机候选技能版本为 0.1.0-dev.10，面向 0.2.1 Stop 绑定修复。当前实际平台与 host 验收仍 pending。正常查询与修改命令见 [操作指南](skills/stata-workbench-shared-session/SKILL.md)。

精确候选身份以 runtime-compatibility.json 为准；dev.9/0.2.0 的 Stop 双 ID 缺陷保留为历史，旧验收不自动转给本版。

<a id="demo"></a>

<a href="https://www.youtube.com/watch?v=A7YuiUoPKx4"><img src="https://i.ytimg.com/vi/A7YuiUoPKx4/maxresdefault.jpg" alt="观看 Agent 使用共享会话 skill" width="560"></a>
<br><sub>Stata 共享会话实测：Codex 回执、退出码与 Stop 恢复（1:30）· 英文 / 繁体中文字幕 · 合成数据</sub>

[观看 Agent 使用共享会话 skill](https://www.youtube.com/watch?v=A7YuiUoPKx4)，对 Stata 已载入的数据运行 do 文件、读取执行回执，再停止第二项任务。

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

安装器默认只列计划。pending 时 `--apply` 在任何写入前拒绝；主管补齐发布 tag 和已审验收记录后
才可按明确安装任务执行。安装器只验证兼容记录结构，不证明本地 runtime 或实际平台验收。
当前 skill 自带兼容记录和校验器，已有版本不覆盖，原路由备份置于技能扫描目录之外。
不触碰扩展、研究会话或 licensed runtime。guide-only 只验证文档接口；最终核对必须用
完整 pins、相同 checkout 和 `--vsix` 指定的已审查 VSIX，见 [英文说明](README.md#checks-and-final-pinning)。

<a id="boundaries"></a>

## 限制

- skill 不包含 runtime，只能在用户已在运行的 Stata Workbench Shared Session 里使用。
- 0.2.1 候选的平台与 host 验收仍为 pending，`runtime-compatibility.json` 记录目前的锁定值；[rc.7.45 记录](archive/rc745/README.md) 的平台结果不适用于 0.2.1。
- 安装器的合成测试在 Ubuntu 与 macOS CI 上运行；Windows 上的安装不在 CI 范围内。
- 目前的 agent 检查是阅读测试：Claude Code 子 agent 与 Codex 会话阅读 SKILL.md 0.1.0-dev.7 后，在 10 题操作测验中得 19/20 与 17/20（及格线 16，安全题不得零分）。各 agent 产品通过已安装路径的实际运行，以及 Claude Code、Codex 以外的 agent，都还没检查。
- 第一次运行前，先读 [中文 agent 入口](AGENTS.zh-CN.md)。

[旧 rc.7.45 指南](archive/rc745/README.md) 和旧 checker 仅供历史证据，未随当前 skill 安装；
旧平台/阅读测试不是此候选验收。仓库不得加入研究数据、日志、私密回执、凭据或本机身份。

<img src="assets/hero-rc745.svg" alt="示意图：VS Code 编辑器中的使用者，与通过 tools/shared_stata.py --file 提交的 Agent，逐一向同一个可见的 Stata Terminal 发出请求；成功运行留下 runtime-execution.do、run.log 与 result.json，由 scripts/rc745_receipt_check.py 离线核对" width="900">
<br><sub>示意图为历史 rc.7.45 路线：agent 用 shared_stata.py 提交已保存的 do 文件，离线 checker 核对回执。0.2.1 候选改用已安装扩展的 tools/workbench_agent.py，见 SKILL.md。</sub>

## 相关项目

- [clauder-rstudio-workbench](https://github.com/lzhs1995/clauder-rstudio-workbench)：RStudio agent 工作台，含 ClaudeR 连接、compareGroups 表格与成对 CMAverse 中介分析。
- [mplus-methods-notes](https://github.com/lzhs1995/mplus-methods-notes)：Mplus 教学笔记与合成示例。
- [thesis-refiner](https://github.com/lzhs1995/thesis-refiner)：以证据追溯精炼论文，用 NotebookLM 审阅冻结的 PDF 并在本地核验。

[MIT 许可](LICENSE)
