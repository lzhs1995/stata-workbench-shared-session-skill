<div align="center">

<img src="media/icon.png" alt="Operating skill guide icon" width="96">

# Stata Workbench Shared Session — operating skill

**An agent skill for running Stata inside your existing Stata Workbench Shared Session, so you and the agent share one visible session and every run leaves a receipt.**

[![Skill and receipt controls](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-39744b)](LICENSE)
[![Runtime v0.2.1](https://img.shields.io/badge/runtime-v0.2.1-39744b)](https://github.com/lzhs1995/stata-workbench-shared-session/releases/tag/v0.2.1)

English | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md)

[Watch the demo](#demo) · [Features](#features) · [Architecture](#architecture) · [Install the skill](#install-the-skill) · [Limits](#boundaries) · [Checks](#checks) · [Related projects](#related-projects) · [Changelog](#changelog) · [Citation](#citation) · [Star History](#star-history)

<img src="assets/hero.svg" alt="Diagram of the runtime v0.2.1 and skill 0.1.0-dev.10 daily route: a person in an ordinary VS Code window runs the .do file with Cmd/Ctrl+Shift+D and opens the Stata Terminal with Cmd/Ctrl+Shift+C while the baseline regression stays in memory; Claude Code, Codex, Gemini, Copilot and OpenCode call tools/workbench_agent.py (sessions, status, run or propose-edit, reconcile or continue) through a local 127.0.0.1 bridge with Bearer auth into the same queue; the person watches live output in the same visible Stata Terminal, can press Stop (STOPPED_NO_RETRY), accepts or rejects write-only diff proposals, and each run leaves local workflow receipts" width="900">

</div>

Skill **0.1.0-dev.10** ([prerelease](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases/tag/v0.1.0-dev.10)) pairs with the ordinary-window
**Shared Session [v0.2.1](https://github.com/lzhs1995/stata-workbench-shared-session/releases/tag/v0.2.1)**.
[runtime-compatibility.json](runtime-compatibility.json) pins the release tag,
commit and bundle/VSIX hashes and lists the reviewed acceptance evidence. The
SKILL.md packaged in dev.10 keeps its pre-release wording ("0.2.1 candidate",
"pending"); where the two differ, the compatibility record is authoritative.

> **Unified 4-Tier Dual-Tool Stata Routing (`scripts/stata_route_advisor.py`, zero closed-source binaries):** Before starting any Stata engine, agents run the stdlib offline advisor (`dispatch=false`) to route binary `.dta` (`117–121`) header/checksum audits to **`TIER_0`** (Python, `0` engines), isolated-root read-only native-GUI checks (`< 10` side-effect-free commands, `< 30,000 ms`, `< 262,144` UTF-8 bytes, `0` writes) to **`TIER_1`** (`mhjung0822/stata-mcp 0.15.0` when locally installed; see [Tier-1 light-mode guardrails](skills/stata-workbench-shared-session/references/mhjung-light-mode-guardrails.md)), heavy `.do` engineering (writes/exports, `graph export`, `putdocx`, `log close`, `>= 262,144 B` or `>= 30,000 ms`, `frame` joins, `estimates` chains, `Stop` checkpoint restoration, and write-only `propose-edit` Diff approval) to **`TIER_2`** (**Stata Workbench Shared Session**), and frozen unattended batch / `set sortseed` / `set maxvar >= 3000` / R-Mplus pipelines to **`TIER_3`** (see [empirical routing cases](skills/stata-workbench-shared-session/references/empirical-routing-cases.md) and the [3-case longitudinal survey routing benchmark](docs/EMPIRICAL-ROUTING-BENCHMARK-2026-12.md)).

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
for Codex, Claude Code and generic shell-capable hosts. No native hooks are
claimed, and the host checks were read-only (see [Limits](#boundaries)).

## Reviewed release package

Skill 0.1.0-dev.10 targets the 0.2.1 Stop-binding successor. The release tag, commit and package hashes are pinned in `runtime-compatibility.json`. The historical dev.9/0.2.0 candidate has a known request-ID/run-ID mismatch; preserve its receipts and use the selected installed client only after its exact build is verified.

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

## Features

![Three original VS Code crops show four scores, a running loop and the Stop notification. Log and checker excerpts appear below.](assets/features.png)

*Figure 1. Three crops from the original VS Code recording used for the [published demo](https://www.youtube.com/watch?v=A7YuiUoPKx4). Times refer to the raw recording. All four scores are synthetic. The text beneath the screenshots comes from the inspection run’s log and offline check.*

<a id="1-submit-a-saved-do-file-to-the-open-session"></a>

### 1. Read the four scores in Stata Terminal

At 00:26.008 the terminal shows `setup-film.do` completed with return code 0 and lists 2, 4, 6 and 8. The agent then submits `inspect.do` to that same session. Its `run.log` records `N=4 mean=5`. The matching line is preserved in `evidence/execution-excerpts.json`.

<a id="2-read-the-result-in-the-run-log"></a>

### 2. Follow a second command as it runs

At 00:39.082 the terminal reports that one score changed. The second job then enters a loop and prints `DEMO_LOOP_STARTED`. The visible output lets the operator see which job is active before pressing Stop.

<a id="3-check-what-actually-ran"></a>

### 3. Read the Stop notification and session status

At 00:50.012 Workbench reports that it stopped the request and restored the pre-run checkpoint when one existed. The status bar shows `Stata: IDLE`. The separate excerpt from `evidence/offline-check.json` records the **earlier inspection run**: its log hash and executed file bytes matched, and the checker returned `PASS`. [Receipt guide](archive/rc745/references/receipts-rc745.md)

## Architecture

![The skill installer, the companion extension that dispatches a do-file to an existing Stata session, and the offline checker reading the receipt](assets/architecture.png)

*Figure 2. Installation, execution and offline verification for the pinned runtime. Solid arrows indicate requests or actions. Dashed arrows indicate reads or results.*

Figure 2 and the list below show the historical rc.7.45 route. On the 0.2.1 route the installed extension's `tools/workbench_agent.py` replaces `tools/shared_stata.py`, and the rc.7.45 checkers are not installed; see [SKILL.md](skills/stata-workbench-shared-session/SKILL.md) and the [rc.7.45 record](archive/rc745/README.md).

- **Install the guidance.** `scripts/install.py` reads `runtime-compatibility.json` and previews changes to the Claude, Codex and `.agents` skill routes. Applying the plan copies the skill and checkers into a versioned directory. The extension and licensed Stata are installed separately.
- **Run in the existing session.** The companion runtime supplies `tools/shared_stata.py`. After checking that the intended window and backend are ready, the client can send one `POST /run-command` to that window’s loopback bridge. A failed preflight can leave the request unsent. An uncertain outcome never triggers an automatic resend. [Pinned client](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L160)
- **Verify the receipt.** `scripts/rc745_receipt_check.py` compares `wire-request.json`, `response.json`, `result.json` and `run.log`. For file-based runs with source evidence, it also compares the hash and byte count of `runtime-execution.do` with `execution-source.json`. A pass verifies the recorded execution and identity. The analyst still interprets the result. [Checker](scripts/rc745_receipt_check.py)

## Install the skill

**Ask your agent**

> Read AGENTS.md in https://github.com/lzhs1995/stata-workbench-shared-session-skill. Run the installer as a dry run and show me the proposed route changes before anything is applied.

Skill installation is distinct from extension/runtime installation. It neither
launches Stata/VS Code nor installs the licensed runtime. Without `--apply`
the following command only reports the plan:

```sh
python3 -B scripts/install.py --prefix /absolute/skill-storage
```

The dev.10 record is pinned, so an explicitly requested installation uses the
same command with `--apply`. For a record that is still pending, apply is refused
before any destination or route mutation. The installer validates manifest structure;
it does not prove that the local extension or platform has passed acceptance.

It copies the current skill plus its compatibility record and validator into
`<prefix>/<skillVersion>/`, then links Claude, Codex and `.agents` routes. Existing
routes are backed up outside skill discovery folders; installed versions are
never overwritten. Historical rc.7.45 checkers are not shipped on this route.
A plain copy of the installed skill keeps its compatibility record beside SKILL.md.

<a id="boundaries"></a>

## Limits

- The skill does not include the runtime. It works only in a Stata Workbench Shared Session the person already runs.
- Acceptance of 0.2.1 is recorded in `runtime-compatibility.json`. On macOS, a person and an agent shared one session through four scenarios: shared memory, Stop then continue, diff proposals, and closing one window while the other keeps its session. Windows passed deployment, the skill tests and a live two-window check. Codex, Claude Code, Gemini (Antigravity), OpenCode and Copilot each ran only the read-only `sessions` and `status` commands through the installed client. The platform results in the [rc.7.45 record](archive/rc745/README.md) do not apply to 0.2.1.
- The installer is covered by synthetic tests on Ubuntu and macOS CI. Installing on Windows is not covered by CI.
- Earlier reading tests: a Claude Code subagent and a Codex session read SKILL.md 0.1.0-dev.7 and scored 19/20 and 17/20 on a 10-question operating test (pass line 16, no zero on the safety questions). A run, Stop or edit proposal started from each of the five agent products has not been checked separately.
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
<br><sub>The figure shows the historical rc.7.45 route: the agent sent a saved do-file with shared_stata.py and an offline checker read the receipt. Runtime 0.2.1 uses the installed extension's tools/workbench_agent.py instead (see SKILL.md).</sub>

| Repository | Role |
| --- | --- |
| [Shared Session](https://github.com/lzhs1995/stata-workbench-shared-session) | Runtime and versioned releases; v0.2.1 is the current pinned release |
| [Operating skill](https://github.com/lzhs1995/stata-workbench-shared-session-skill) | Separately versioned instructions and compatibility gates |
| [Next](https://github.com/lzhs1995/stata-workbench-next) | Historical development preview; its evidence is not daily 0.2.1 acceptance |

This repository contains instructions, offline controls and synthetic tests.
Keep research data, logs, private receipts, credentials and local identities out.

## Related projects

![Figure 3. The skill pins the Shared Session runtime. The runtime supplies the Stata backend. Workbench Next and Stata-AI-Skill appear for comparison.](assets/related-projects.png)

Checked on 2026-12-08 at 19:14 Taipei time. GitHub lists this skill and all four projects as non-forks. For the three rows labelled `AGPL-3.0` by GitHub, the package manifests specify `AGPL-3.0-or-later`.

### Workbench family

| Project and source | Relationship | Stars | GitHub SPDX | Latest `main` commit (UTC) |
| --- | --- | ---: | --- | --- |
| [lzhs1995/stata-workbench-shared-session](https://github.com/lzhs1995/stata-workbench-shared-session) | Companion extension. Its client submits a do-file to the visible session already running in VS Code. Skill 0.1.0-dev.10 targets runtime 0.2.1 ([compatibility record](runtime-compatibility.json)); the earlier `v0.1.3-rc.7.45` pin is archived. | 1 | `AGPL-3.0` | [2026-12-07 22:50:17](https://github.com/lzhs1995/stata-workbench-shared-session/commit/634ae2b41f6383264c45aa1cd93444f05e4678ad) |
| [lzhs1995/stata-workbench-next](https://github.com/lzhs1995/stata-workbench-next) | Development preview in the same family. Uses a separate extension ID and publishes its own builds. | 0 | `AGPL-3.0` | [2026-12-07 04:16:34](https://github.com/lzhs1995/stata-workbench-next/commit/3928dd01432f9be4289ca3bab43bf8b7e870e7df) |

[Compatibility pin](runtime-compatibility.json) · [Single submission](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L195) · [Extension identity](https://github.com/lzhs1995/stata-workbench-next/blob/3928dd01432f9be4289ca3bab43bf8b7e870e7df/package.json#L2-L8)

### External projects

| Project and source | Relationship | Stars | GitHub SPDX | Latest `main` commit (UTC) |
| --- | --- | ---: | --- | --- |
| [ZihaoVistonWang/Stata-AI-Skill](https://github.com/ZihaoVistonWang/Stata-AI-Skill) | Direct comparison. Both provide an agent entry point for Stata. Its Rust service accepts `POST /execute` on loopback, by default on port 19522. | 4 | `MIT` | [2026-08-20 13:00:38](https://github.com/ZihaoVistonWang/Stata-AI-Skill/commit/8ed19243fbb4864b6177b5a855de14fda55771c7) |
| [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) | Indirect dependency through the extension. The pinned runtime uses `mcp-stata==1.26.1`. Upstream `main` declares version 3.3.0 and exposes the MCP server CLI. | 92 | `AGPL-3.0` | [2026-05-11 08:17:45](https://github.com/tmonk/mcp-stata/commit/a2f9c4abc2c7662e73684f8cf954895c6806ea27) |

[Execution endpoint](https://github.com/ZihaoVistonWang/Stata-AI-Skill/blob/8ed19243fbb4864b6177b5a855de14fda55771c7/src/main.rs#L927) · [Server CLI](https://github.com/tmonk/mcp-stata/blob/a2f9c4abc2c7662e73684f8cf954895c6806ea27/pyproject.toml#L55) · [Runtime constraints](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/examples/platform-acceptance/service-constraints.txt#L29-L30)

This update copies no code from either external project.

### More projects by the author

- [clauder-rstudio-workbench](https://github.com/lzhs1995/clauder-rstudio-workbench): an RStudio agent workbench with the ClaudeR connection, compareGroups tables and paired CMAverse mediation.
- [mplus-methods-notes](https://github.com/lzhs1995/mplus-methods-notes): teaching notes and synthetic Mplus examples.
- [thesis-refiner](https://github.com/lzhs1995/thesis-refiner): evidence-traced thesis refinement, with NotebookLM review of a frozen PDF and local verification.

## Changelog

| Version | Changes | Release Date |
| --- | --- | --- |
| [0.1.0-dev.10](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases/tag/v0.1.0-dev.10) (pre-release) | Reviewed dev.10 operating skill paired with Stata Workbench Shared Session v0.2.1 (separate request/Terminal run IDs, exact server target check, one-dispatch Stop binding). | 2026-12-09 |
| [0.1.0-dev.5](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases/tag/v0.1.0-dev.5) (pre-release) | Compound empirical result keys, exact declared-cell checks and cached-postprocessing boundaries. | 2026-09-27 |

Full history: [CHANGELOG.md](CHANGELOG.md) and [Releases](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases).

## Citation

If Stata Workbench Shared Session Skill contributes to published work, please cite it:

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

GitHub's "Cite this repository" button in the sidebar produces the same APA and BibTeX entries from [CITATION.cff](CITATION.cff).

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=lzhs1995/stata-workbench-shared-session-skill&type=Date)](https://star-history.com/#lzhs1995/stata-workbench-shared-session-skill&Date)

[MIT License](LICENSE)
