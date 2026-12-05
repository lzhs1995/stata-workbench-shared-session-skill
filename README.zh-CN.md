# Stata Workbench Shared Session — 操作 skill

[English](README.md) | 简体中文 | [繁體中文](README.zh-TW.md)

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

[观看 Agent 使用共享会话 skill](https://www.youtube.com/watch?v=A7YuiUoPKx4)，对 Stata 已载入的数据运行 do 文件、读取执行回执，再停止第二项任务。

## 安装与验证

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

[旧 rc.7.45 指南](archive/rc745/README.md) 和旧 checker 仅供历史证据，未随当前 skill 安装；
旧平台/阅读测试不是此候选验收。仓库不得加入研究数据、日志、私密回执、凭据或本机身份。
