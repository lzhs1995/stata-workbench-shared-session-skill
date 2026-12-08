<div align="center">

<img src="media/icon.png" alt="Operating skill guide icon" width="96">

# Stata Workbench Shared Session — operating skill

**An agent skill for running Stata inside your existing Stata Workbench Shared Session, so you and the agent share one visible session and every run leaves a receipt.**

[![Skill and receipt controls](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-39744b)](LICENSE)
![Runtime 0.2.1 candidate pending](https://img.shields.io/badge/runtime-0.2.1_candidate_pending-555)

English | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

[Watch the demo](#demo) · [Install the skill](#install-the-skill) · [Limits](#boundaries) · [Checks](#checks)

<img src="assets/hero.svg" alt="Diagram of the runtime v0.2.1 and skill 0.1.0-dev.10 daily route: a person in an ordinary VS Code window runs the .do file with Cmd/Ctrl+Shift+D and opens the Stata Terminal with Cmd/Ctrl+Shift+C while the baseline regression stays in memory; Claude Code, Codex, Gemini, Copilot and OpenCode call tools/workbench_agent.py (sessions, status, run or propose-edit, reconcile or continue) through a local 127.0.0.1 bridge with Bearer auth into the same queue; the person watches live output in the same visible Stata Terminal, can press Stop (STOPPED_NO_RETRY), accepts or rejects write-only diff proposals, and each run leaves local workflow receipts" width="900">

</div>

Skill **0.1.0-dev.10** describes the ordinary-window **Shared Session 0.2.1
candidate**. The exact candidate commit and bundle/VSIX hashes are recorded in
[runtime-compatibility.json](runtime-compatibility.json); the release tag and
live compatibility remain **pending**. This is not a released or live-accepted
pairing; there is no asserted public 0.2.1 download URL.

Start at [SKILL.md](skills/stata-workbench-shared-session/SKILL.md),
[agent onboarding](AGENTS.md) ([中文](AGENTS.zh-CN.md)), and
[macOS/Windows workflow examples](skills/stata-workbench-shared-session/references/daily-workflow.md).
The installed extension supplies `tools/workbench_agent.py`; locate it using
`code --locate-extension lzhs1995.stata-workbench-shared-session`.

Use an explicitly selected ordinary-window session and keep its workflow and
receipts. Max **two** Stata sessions, including two windows in one profile;
work within each session is serial. The seven public commands are sessions,
status, run, stop, propose-edit, reconcile and continue. Unknown execution is
not retried. Human diff Accept writes only; Stop or Accept never triggers an
automatic run. See [host rules](skills/stata-workbench-shared-session/references/host-entry.md)
for Codex, Claude Code and generic shell-capable hosts. No native hooks or
actual-host acceptance are claimed for this candidate.

## Reviewed candidate package

Skill 0.1.0-dev.10 targets the 0.2.1 Stop-binding successor. Exact candidate commit and package hashes are recorded in `runtime-compatibility.json` when available. Release tag, installation and full compatibility remain pending. The historical dev.9/0.2.0 candidate has a known request-ID/run-ID mismatch; preserve its receipts and use the selected installed client only after its exact build is verified.

Use the client in the chosen window's installed extension. With the path to that client in `WB_AGENT`, use the following commands in a shell. Replace the session, workflow directory, content file and proposal ID with the values for the active task.

```sh
python3 -B "$WB_AGENT" status --session SESSION_ID
python3 -B "$WB_AGENT" propose-edit --workflow /abs/receipts/stage01 --content-file /abs/proposals/change.do --reason 'Apply the requested edit'
python3 -B "$WB_AGENT" reconcile --workflow /abs/receipts/stage01 --proposal-id PROPOSAL_ID
```

The workflow directory comes from the original run. Use the proposal ID returned for that workflow to read its decision. On Windows, invoke the same arguments with the installed Python and client paths shown in the [daily workflow](skills/stata-workbench-shared-session/references/daily-workflow.md).

<a id="demo"></a>

<a href="https://www.youtube.com/watch?v=A7YuiUoPKx4"><img src="https://i.ytimg.com/vi/A7YuiUoPKx4/maxresdefault.jpg" alt="Watch an agent use the shared-session skill" width="560"></a>
<br><sub>Stata Workbench Skill: receipts, exit codes and Stop recovery (1:30) · English / 繁體中文 captions · synthetic data</sub>

[Watch an agent use the shared-session skill](https://www.youtube.com/watch?v=A7YuiUoPKx4) to run a do-file against data already loaded in Stata, inspect the execution receipt and stop a second job.

## Install the skill

**Ask your agent**

> Read AGENTS.md in https://github.com/lzhs1995/stata-workbench-shared-session-skill. Run the installer as a dry run and show me the proposed route changes before anything is applied.

Skill installation is distinct from extension/runtime installation. It neither
launches Stata/VS Code nor installs the licensed runtime. In this pending
candidate the following command only reports the plan and blocking fields:

```sh
python3 -B scripts/install.py --prefix /absolute/skill-storage
```

Apply is refused before any destination or route mutation until the supervisor
completes the release tag and reviewed acceptance record. Once pinned, an explicitly requested installation
uses the same command with `--apply`. The installer validates manifest structure;
it does not prove that the local extension or platform has passed acceptance.

It copies the current skill plus its compatibility record and validator into
`<prefix>/<skillVersion>/`, then links Claude, Codex and `.agents` routes. Existing
routes are backed up outside skill discovery folders; installed versions are
never overwritten. Historical rc.7.45 checkers are not shipped on this route.
A plain copy of the installed skill keeps its compatibility record beside SKILL.md.

<a id="boundaries"></a>

## Limits

- The skill does not include the runtime. It works only in a Stata Workbench Shared Session the person already runs.
- Platform and host acceptance of the 0.2.1 candidate is pending; `runtime-compatibility.json` records what is pinned so far. The platform results in the [rc.7.45 record](archive/rc745/README.md) do not apply to 0.2.1.
- The installer is covered by synthetic tests on Ubuntu and macOS CI. Installing on Windows is not covered by CI.
- Agent checks so far are reading tests: a Claude Code subagent and a Codex session read SKILL.md 0.1.0-dev.7 and scored 19/20 and 17/20 on a 10-question operating test (pass line 16, no zero on the safety questions). A live run through an installed route by each agent product, and agents other than Claude Code and Codex, have not been checked.
- Read [AGENTS.md](AGENTS.md) before the first run.

<a id="checks"></a>

## Checks and final pinning

```sh
python3 -B -m unittest discover -s tests -p 'test_daily_*.py' -v
python3 -B -m unittest discover -s tests -p 'test_install.py' -v
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/candidate --guide-only
# Only after exact build pins are filled, with the corresponding checkout and VSIX:
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/pinned-runtime --vsix /abs/reviewed.vsix
```

Guide-only mode checks current examples against the real CLI parser and confirms
the documented command IDs. Its distinct result does not certify pins. Full
validation requires the pinned commit, package ID/version, client and bundle
hashes, matching VSIX and reviewed acceptance record. Candidate CI checks local
synthetic guide/compatibility behavior and does not fetch a guessed runtime tag.
Final exact-build checks belong to the supervisor after integration.

## History and project family

The [rc.7.45 guide and compatibility record](archive/rc745/README.md) preserve
previous bytes solely for historical use. Its profile/port route, receipt
checkers and platform/readability evidence do not apply to 0.2.1.

<img src="assets/hero-rc745.svg" alt="Diagram: a person in the VS Code editor and an agent using tools/shared_stata.py --file send requests one at a time to one visible Stata Terminal; a successful run leaves runtime-execution.do, run.log and result.json, which scripts/rc745_receipt_check.py checks offline" width="900">
<br><sub>The figure shows the historical rc.7.45 route: the agent sent a saved do-file with shared_stata.py and an offline checker read the receipt. The 0.2.1 candidate uses the installed extension's tools/workbench_agent.py instead (see SKILL.md).</sub>

| Repository | Role |
| --- | --- |
| [Shared Session](https://github.com/lzhs1995/stata-workbench-shared-session) | Runtime and versioned releases; 0.2.1 is the current candidate target |
| [Operating skill](https://github.com/lzhs1995/stata-workbench-shared-session-skill) | Separately versioned instructions and compatibility gates |
| [Next](https://github.com/lzhs1995/stata-workbench-next) | Historical development preview; its evidence is not daily 0.2.1 acceptance |

This repository contains instructions, offline controls and synthetic tests.
Keep research data, logs, private receipts, credentials and local identities out.

## Related projects

- [clauder-rstudio-workbench](https://github.com/lzhs1995/clauder-rstudio-workbench): an RStudio agent workbench with the ClaudeR connection, compareGroups tables and paired CMAverse mediation.
- [mplus-methods-notes](https://github.com/lzhs1995/mplus-methods-notes): teaching notes and synthetic Mplus examples.
- [thesis-refiner](https://github.com/lzhs1995/thesis-refiner): evidence-traced thesis refinement, with NotebookLM review of a frozen PDF and local verification.

[MIT License](LICENSE)
