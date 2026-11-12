# Host instructions / 代理入口

## English

Codex and Claude Code use their normal shell tool to invoke the installed
`tools/workbench_agent.py`. Keep the workflow path in task state, return control
after submission, and poll status/reconcile. There is one shared implementation;
no native Stop/diff/continue hook is installed by these Markdown instructions.
Use this project instruction in a shell-capable host:

> Use the installed Workbench agent CLI with an explicitly selected sessionId.
> Keep original workflow paths and receipts. Never retry unknown execution,
> reroute a lost/busy session, auto-continue after Stop, or infer run permission
> from Accept. Propose Stata source edits through propose-edit; never use native
> Edit/Write/apply_patch or shell redirection to overwrite those target files.
> Honor dirty-buffer/version/SHA conflicts and wait for the person's saved
> version. Route fresh user Stop/continue intent explicitly. Report raw status,
> origin, physical visibility and receipt verdict without inventing success.

These instructions are not an OS write sandbox: shell access can bypass a
host's Edit/Write rules. Hard write isolation needs its own verified boundary.
Gemini, OpenCode, Copilot and other hosts may read the same Markdown and invoke
the same CLI when they have shell access; actual discovery/activation is not
established for them. Codex/Claude ordinary-window actual-host acceptance is
also pending for this exact candidate. Offline guide checks are not live tests.

## 简体中文

Codex 与 Claude Code 用各自的普通 shell 工具调用已安装扩展中的
`tools/workbench_agent.py`，保存返回的 workflow 路径，提交后归还控制并继续
status/reconcile 观察。这份 Markdown 不安装原生 Stop/diff/continue 钩子。
项目指令可写为：

> 只通过已安装的 Workbench agent CLI 和明确选择的 sessionId 执行 Stata。
> 保留原 workflow 和回执；未知执行结果不重试，不改绑忙碌或丢失的会话。
> Stop 后不自动继续，Accept 只写文件，不授权运行。目标 Stata 源码必须经
> propose-edit 和人的 diff Accept；不要用 Edit/Write/apply_patch 或 shell
> 重定向绕过。遇 dirty/version/SHA 冲突，保留用户修改并等其保存。
> Stop/continue 必须对应新的用户意图；如实报告状态、来源、可见性与原回执。

最多两个 Stata 会话，同一普通 VS Code profile 中的两个窗口也计入上限；每个
会话内部串行。原生 host 取消不等于 Workbench Stop，后台 worker 可能继续。
这些是 host 操作规则，不是 OS 文件写入沙箱。Gemini/OpenCode/Copilot 仅有
通用入口说明，不能声称已实测；Codex/Claude 的此候选普通窗口验收同样待完成。
操作例子见 [daily workflow](daily-workflow.md)，规则以 [SKILL.md](../SKILL.md) 为准。
