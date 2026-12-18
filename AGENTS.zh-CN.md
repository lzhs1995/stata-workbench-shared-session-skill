# Agent 入口 — Shared Session 0.2.2 candidate 与四级 Stata 统一路由

[English](AGENTS.md) | 简体中文

先读 [SKILL.md](skills/stata-workbench-shared-session/SKILL.md)（含 Step 0 零引擎四级路由顾问 `scripts/stata_route_advisor.py`），再读
[双平台操作例子](skills/stata-workbench-shared-session/references/daily-workflow.md)、
[Tier-1 mhjung 轻模式六条护栏](skills/stata-workbench-shared-session/references/mhjung-light-mode-guardrails.md)、
[跨调查实证分流案例](skills/stata-workbench-shared-session/references/empirical-routing-cases.md)
和[双语 host 规则](skills/stata-workbench-shared-session/references/host-entry.md)。
本版 skill 为 0.1.0-dev.11（对应 0.2.2 `build-13` 候选版）；精确候选 commit 和 bundle/VSIX SHA 已记录，
发布 tag 和全平台多 host 兼容验收仍 pending。
兼容性见 runtime-compatibility.json，pending 时安装器拒绝 apply。

通过 `code --locate-extension lzhs1995.stata-workbench-shared-session` 找到已安装的
`tools/workbench_agent.py`，不用旧 tag checkout 的客户端代替。用户手动启动预期的
普通 VS Code 窗口，默认不自动加载 Stata。最多两会话，同 profile 的两个窗口也计入；
每会话内部串行。sessions/status 后选择准确 sessionId，此后保持原 workflow 绑定。

七个命令：sessions/status/run/stop/propose-edit/reconcile/continue。run 返回后台
worker 的 workflow，保留路径并核对原回执；未知执行不重试。原生 host 取消不等于
Workbench Stop。目标源码必须经 dirty/version/SHA 检查和人的 diff Accept；不能
直接写目标文件绕过。Accept 只写文件，不运行。Stop 后继续需要新用户意图和明确
选定的已保存文件，不能推测续跑行号。host 规则不是 OS 文件写入沙箱。

Codex/Claude 使用相同 shell CLI。Gemini/OpenCode/Copilot 可读同一通用说明，但
不能声称各 host 已完成发现、执行或人工交互验收。旧 rc.7.45 阅读测试/平台结果仅属
[历史归档](archive/rc745/README.md)。修改规则和离线命令见 [AGENTS.md](AGENTS.md)。
