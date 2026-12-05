<div align="center">

<img src="media/icon.png" alt="Operating skill icon: a guide page with a check mark" width="96">

# Stata Workbench Shared Session — operating skill

**An agent skill for running Stata inside your existing Stata Workbench Shared Session, so you and the agent share one visible session and every run leaves a receipt.**

[![Skill and receipt controls](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-39744b)](LICENSE)
[![Runtime v0.1.3-rc.7.45 pre-release](https://img.shields.io/badge/runtime-v0.1.3--rc.7.45_pre--release-555)](https://github.com/lzhs1995/stata-workbench-shared-session/releases/tag/v0.1.3-rc.7.45)

English | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

[Watch the demo](#demo) · [Install the skill](#install-the-skill) · [Limits](#boundaries) · [Checks](#checks)

<img src="assets/hero.svg" alt="Diagram: a person in the VS Code editor and an agent using tools/shared_stata.py --file send requests one at a time to one visible Stata Terminal; a successful run leaves runtime-execution.do, run.log and result.json, which scripts/rc745_receipt_check.py checks offline" width="900">

</div>

Operating skill for agents that run Stata in the user's existing
[Stata Workbench Shared Session](https://github.com/lzhs1995/stata-workbench-shared-session),
so that the person and the agent share one visible Stata session.

This version describes runtime **v0.1.3-rc.7.45** (pre-release). Pins, platform
results and the agent route are in `runtime-compatibility.json`; CI checks the
skill against a checkout of that tag. The skill itself is version `0.1.0-dev.8`
in the same file; the newest GitHub pre-release of this repository, `v0.1.0-dev.5`, is older.

Start with [SKILL.md](skills/stata-workbench-shared-session/SKILL.md). It is
ordered for use: what the runtime is, who runs the code, a three-minute start on
macOS and Windows, the full client options, Stop, receipts and exit codes,
troubleshooting, known limitations and platform notes. The references cover
staged work, receipts, author DO preservation, storage, exports, replay and
desktop recovery.

Agents: [AGENTS.md](AGENTS.md) lists which file to read for which task.

<!-- portfolio-stata-navigation-20261110 -->
## Project family · 專案導覽

| Repository | Role · 角色 |
| --- | --- |
| [Shared Session](https://github.com/lzhs1995/stata-workbench-shared-session) | Current runtime line and versioned releases · 現役執行環境與版本發行 |
| [Operating skill](https://github.com/lzhs1995/stata-workbench-shared-session-skill) | Separately versioned agent guidance and runtime compatibility checks · 獨立版本的代理操作指南與執行環境相容檢查 |
| [Next](https://github.com/lzhs1995/stata-workbench-next) | Preview development line with isolated profiles and ports · 使用獨立設定與連接埠的開發預覽版 |

These repositories have different roles and release cycles. Use the runtime and
skill versions named by their compatibility records; Next remains a separate
preview and does not replace an existing research session.

三個倉庫各自維護版本。請依相容紀錄選用執行環境與操作技能；Next 為獨立預覽版，
不會取代現有的研究工作階段。
<!-- /portfolio-stata-navigation-20261110 -->

<a id="demo"></a>

<a href="https://www.youtube.com/watch?v=A7YuiUoPKx4"><img src="https://i.ytimg.com/vi/A7YuiUoPKx4/maxresdefault.jpg" alt="Watch an agent use the shared-session skill" width="560"></a>
<br><sub>Stata Workbench Skill: receipts, exit codes and Stop recovery (1:30) · English / 繁體中文 captions · synthetic data</sub>

[Watch an agent use the shared-session skill](https://www.youtube.com/watch?v=A7YuiUoPKx4) to run a do-file against data already loaded in Stata, inspect the execution receipt and stop a second job.

## Install the skill

**Ask your agent**

> Read AGENTS.md in https://github.com/lzhs1995/stata-workbench-shared-session-skill. Run the installer as a dry run and show me the proposed route changes before anything is applied.

Installation is separate from the runtime: it never updates Workbench, restarts
a backend or contacts another agent.

```sh
python3 -B scripts/install.py --prefix /absolute/skill-storage
# Inspect the proposed changes, then:
python3 -B scripts/install.py --prefix /absolute/skill-storage --apply
```

The installer copies the skill and its receipt checkers into
`<prefix>/<skillVersion>/`, then points the Claude, Codex and `.agents` skill
routes at it. Existing routes are kept as timestamped backups; an existing
version directory is never overwritten.

<a id="boundaries"></a>

## Limits

- The skill does not include the runtime. It works only in a Stata Workbench Shared Session the person already runs.
- Platform results are those of the pinned runtime in `runtime-compatibility.json`: macOS arm64 and Windows 11 x64 were tested with the published VSIX; macOS Intel and Windows Server 2022 are covered by CI only; Windows 10, Windows on ARM and Linux are not verified.
- The installer is covered by synthetic tests on Ubuntu and macOS CI. Installing on Windows is not covered by CI.
- Agent checks so far are reading tests: a Claude Code subagent and a Codex session read SKILL.md 0.1.0-dev.7 and scored 19/20 and 17/20 on a 10-question operating test (pass line 16, no zero on the safety questions). A live run through an installed route by each agent product, and agents other than Claude Code and Codex, have not been checked.
- Read the rules in [AGENTS.md](AGENTS.md) under "Before you run anything" before the first run.

## Checks

```sh
python3 -B -m unittest discover -s tests
# With a runtime checkout at the pinned tag:
STATA_WORKBENCH_RUNTIME=/abs/runtime python3 -B -m unittest discover -s tests
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/runtime
# Also compare the released VSIX with its pin:
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/runtime --vsix /abs/stata-workbench-shared-session-0.1.3-rc.7.45.vsix
```

`runtime_contract_check.py` fails when SKILL.md, its references, a README or
AGENTS.md mentions a client option or a `stata-workbench.*` command that the
pinned runtime does not have, when a pin differs from the checkout (version,
tag, bundle, client constants, and the tag commit when the runtime root is a git
checkout), or when it checked nothing. `vsixSha256` is compared only with a
file passed by `--vsix`. Pins it could not compare are listed in `notChecked`.

Without `--vsix`, and with the runtime root as a git checkout, a passing check prints JSON that includes these fields (excerpt):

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

The full output also lists the counts of options and commands checked and every Markdown file read; it ends with `"problems": []`. With the runtime checkout, the unit tests end with `Ran 38 tests` and `OK`.

This repository contains operating guidance, offline checkers and synthetic
tests only. Never add research data, receipts, private backups or credentials.

## Related projects

- [clauder-rstudio-workbench](https://github.com/lzhs1995/clauder-rstudio-workbench): an RStudio agent workbench with the ClaudeR connection, compareGroups tables and paired CMAverse mediation.
- [mplus-methods-notes](https://github.com/lzhs1995/mplus-methods-notes): teaching notes and synthetic Mplus examples.
- [thesis-refiner](https://github.com/lzhs1995/thesis-refiner): evidence-traced thesis refinement, with NotebookLM review of a frozen PDF and local verification.

[MIT License](LICENSE)
