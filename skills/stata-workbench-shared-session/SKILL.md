---
name: stata-workbench-shared-session
description: "Unified 4-tier Stata routing and human-agent shared-session operating guide: route Tier-0 binary .dta header/checksum audits to Python (0 engines), Tier-1 isolated read-only quick native-GUI checks (<10 cmds, <30,000 ms, <262,144 B, 0 writes) to mhjung0822/stata-mcp 0.15.0 when present, Tier-2 transactional .do engineering (Stop state restoration, PNG/SVG/putdocx, 64K-2M & post-log-close logs, multi-frame/estimates, propose-edit write-only Diff) to Stata Workbench Shared Session in an ordinary VS Code window, and Tier-3 frozen batch/sortseed/Mplus pipelines to headless runtimes. Not for statistical model selection."
---

# Shared Session 0.2.1 candidate

This is skill **0.1.0-dev.10**, prepared for extension
`lzhs1995.stata-workbench-shared-session` **0.2.1 candidate**. It is not a
released or live-accepted pairing. Read `runtime-compatibility.json` from the
skill repository root; an installed copy also carries it beside this file.
The exact candidate commit and bundle/VSIX hashes are recorded, while the
release tag and live compatibility remain pending. These candidate identities
do not authorize installation or certify a runtime. The installer refuses apply
while the record is pending. The release supervisor must confirm the release
tag against the same commit and add reviewed acceptance evidence; never
substitute historical rc.7.45 or Next evidence.

## Step 0: Zero-Hesitation 4-Tier Stata Routing Funnel

Before starting or attaching to any Stata engine, run the offline zero-engine
routing advisor (`scripts/stata_route_advisor.py`) on the intended step or `.do`
script:

```sh
python3 -B scripts/stata_route_advisor.py --intent "describe the step" --do-file /abs/path/stage.do
```

1. **`TIER_0` (0 Stata engines — Python binary `.dta` header / checksum / gate check)**:
   Use when checking `.dta` (`117–121`) dimensions, variable names, SHA-256 manifests or scope cards without decoding value-label definitions, extended missing codes (`.a–.z`), unique-key rows or `strL` blocks.
2. **`TIER_1` (Daily read-only light exploration — `mhjung0822/stata-mcp 0.15.0` native `StataMP` GUI)**:
   Use **only** when `mhjung` is installed locally in an isolated scratch root (`HOME`/`PLUS`/`PERSONAL` isolated) for `< 10` read-only commands (`tab`, `label list`, `char list`, `7 ms` busy `getHelp`), `< 30,000 ms`, `< 262,144 B` output, and `0` disk writes/exports. Obey all 6 rules in [mhjung light-mode guardrails](references/mhjung-light-mode-guardrails.md); if `mhjung` is absent, fall back automatically to `TIER_2`.
3. **`TIER_2` (Heavy transactional `.do` engineering — `Stata Workbench Shared Session (v0.2.1 released; v0.2.2 build-13 candidate)`, this skill's primary runtime)**:
   Mandatory whenever a step writes files (`save`/`export`/`postfile`), exports graphics or reports (`graph export` PNG/SVG, `putdocx`/`putexcel`), runs `log close` / `discard` / `clear all` or emits `>= 262,144 B` (`64K–2M`) logs, chains `frame` joins or `estimates store`, may require **`110/110` transactional `Stop` rollback**, or edits `.do` source via VS Code's write-only `propose-edit` Diff gate.
4. **`TIER_3` (Unattended frozen batch & cross-language pipelines)**:
   Use headless `stata-mp -b do` (`set linesize 255` before `datasignature`) for frozen full-chain rebuilds, `set maxvar >= 3000` wide-table batch runs, and isolated `set sortseed` multi-process comparisons, or route latent mixture / Monte Carlo models to R / Mplus. See [empirical routing cases](references/empirical-routing-cases.md).
5. **Global capacity & disk floor**: Keep total concurrent live Stata engines `<= 2` across hosts and `/System/Volumes/Data` free space `> 20 GB` before heavy checkpoints or writes (`BLOCKED_NO_DISPATCH` when full).

> **Where to type Stata commands / Stata Terminal 位置.** In VS Code, `Stata Terminal` is a
> Webview tab in the editor area at the top. Open it with `Cmd+Shift+C` (Windows:
> `Ctrl+Shift+C`); in a `.do` file, `Cmd+Shift+D` (Windows: `Ctrl+Shift+D`) runs the
> file there. Do not type Stata `do` commands in the OS shell terminal in the bottom panel.
>
> VS Code 的 `Stata Terminal` 是上方编辑器区 Webview 标签页（`Cmd+Shift+C` 或 `.do` 内
> `Cmd+Shift+D`），勿在底部 OS Shell 终端输入 Stata `do` 命令。

Read [daily workflow](references/daily-workflow.md) for macOS/Windows discovery,
complete command examples and outcome handling, and
[host entry](references/host-entry.md) for English/Chinese host instructions.
Use only the installed extension's `tools/workbench_agent.py`, located with
`code --locate-extension lzhs1995.stata-workbench-shared-session`. For a custom
Code instance, include its actual user-data/extension-directory selectors as
shown in the daily workflow; a bare command can find a different installation.
A checkout's client or an old skill receipt checker must not stand in for
those tools.

## Reviewed candidate package

Skill 0.1.0-dev.10 targets the 0.2.1 Stop-binding successor. Exact candidate commit and package hashes are recorded in `runtime-compatibility.json` when available. Release tag, installation and full compatibility remain pending. The historical dev.9/0.2.0 candidate has a known request-ID/run-ID mismatch; preserve its receipts and use the selected installed client only after its exact build is verified.

Use the client in the chosen window's installed extension. With the path to that client in `WB_AGENT`, use the following commands in a shell. Replace the session, workflow directory, content file and proposal ID with the values for the active task.

```sh
python3 -B "$WB_AGENT" status --session SESSION_ID
python3 -B "$WB_AGENT" propose-edit --workflow /abs/receipts/stage01 --content-file /abs/proposals/change.do --reason 'Apply the requested edit'
python3 -B "$WB_AGENT" reconcile --workflow /abs/receipts/stage01 --proposal-id PROPOSAL_ID
```

The workflow directory comes from the original run. Use the proposal ID returned for that workflow to read its decision. On Windows, invoke the same arguments with the installed Python and client paths shown in the [daily workflow](references/daily-workflow.md).

## Bind the person's window

The person opens a local project in an ordinary VS Code profile and runs
**Stata: Start Shared Session** (`stata-workbench.startSession`). Keep
`stataMcp.loadStataOnStartup` false, including inherited settings. The default
bridge port is assigned per window; never select whichever port answers.
Keep at most **two** independent Stata sessions, even for windows in the same
VS Code profile. People and agents take turns within each session. An unrelated
window must not start an engine. Do not launch a replacement to bypass a refusal.

Use Python 3.10 or later. The window and agent shell must share
`STATA_WORKBENCH_HOME`, default `~/.stata-workbench`; clear a legacy
`STATA_WORKBENCH_NEXT_HOME`. Discover sessions and choose the exact sessionId
whose workspace/window the person intended. Never reroute a busy, lost, stale
or identity-mismatched target. Registry tokens remain local.

Use a trusted local workspace; this release does not support untrusted or
remote workspaces. Before Start, check `stataMcp.runtimeRoot` in that window's
effective settings. A nonempty value selects the absolute, verified mcp-stata
1.26.1 virtual-environment folder from which this session makes its private
copy. It overrides server/process environment selection; an invalid source
stops preparation instead of falling back. For an existing custom MCP wrapper,
select the known environment explicitly without rewriting the global MCP
configuration. See the daily workflow for precedence, Windows setup and source
errors. A configuration change does not rebind an existing workflow.

## Seven commands, one durable workflow

| Command | Binding and effect |
| --- | --- |
| `sessions` | Lists local sessions; chooses none and starts none |
| `status --session SESSION_ID` | Observes the explicitly chosen session |
| `run --session SESSION_ID` | Submits one saved file with a new workflow directory; returns after spawning a durable local worker |
| `status --workflow /abs/receipt` | Reads local receipt/worker state; not streaming output |
| `stop --workflow /abs/receipt --user-action 'stop it'` | Honors the user's Stop on the original run; not an execution retry |
| `propose-edit --workflow /abs/receipt` | Proposes bytes for that workflow's original source; only human Accept writes |
| `reconcile --workflow /abs/receipt` | Observes the original receipt and authenticated session; never submits code |
| `continue --workflow /abs/receipt` | Requires fresh user intent and an explicitly selected saved stage; creates a distinct linked workflow |

These are seven public commands (`status` has two modes). The later commands
use the workflow's original session identity; do not add a guessed session or
port. The private worker subcommand is not a host entry point. Use the full
arguments in the daily workflow reference, not these abbreviated table rows.

A run may warm up its selected backend. Keep the returned workflow path and
return control so the person can give further instructions. CLI exit 0, idle
status or a missing event is not execution success. Inspect the original
receipt verdict (`PASS_VISIBLE_SHARED_RUN`), output and agreed deliverables.
`EXECUTION_UNCONFIRMED_NO_RETRY` means observe that original attempt; never
resubmit. A confirmed Stata error can follow partial execution. Submit an
agreed multi-stage task one saved stage at a time and reconcile each receipt;
do not invent per-stage approval when the task already authorizes execution.

## Stop, edit and continue are separate

A native host cancellation is not a Workbench Stop; the detached worker may
remain active. Route the person's Stop through the original workflow, then
reconcile until pause/restoration and readiness are confirmed. External file
writes are not rolled back. Preserve the reported transport origin (`person`
for the UI route, `api` for the CLI) and record the actual operator separately.
An automated UI click can still be labelled `person` by the runtime; that field
alone never proves a human action. Do not relabel automation as human.

The request ID and Terminal run ID are distinct. The 0.2.1 client confirms
`status.requestId` against the original workflow reservation, then dispatches
the current canonical `status.runId`. Keep both IDs and the original receipt;
do not rewrite reservation fields or submit a raw Stop with a guessed ID.
See the [Stop binding contract](references/daily-workflow.md#stop-the-original-workflow)
for the historical dev.9 defect and current refusal boundaries.

For `stop-pending-original-run`, the intent is already durable. If submission
was racing, observe the same workflow; another stop call once the original run
is visible can claim the single allowed Stop dispatch. A lost Stop response
allows observation only, not replay. Never start a replacement run.

For `.do`, `.ado` and `.mata`, put proposed bytes in a separate proposal file
or stdin; **do not first overwrite the target** with Edit/Write/apply_patch or
shell redirection. The receiver shows an immutable, readonly diff. Dirty
buffers, document version/file SHA changes, workspace realpath mismatch,
session generation change and expiry invalidate acceptance. Let the person
save their edits and submit a fresh proposal. Pending proposals do not survive
an extension restart; interrupted writes remain unknown. Query a lost response
by its durable proposal ID instead of replaying the write.

**Accept writes only. Never run or continue automatically after Accept or Stop.**
Continue requires fresh user intent, a confirmed paused parent, the same ready
restored generation, no intervening completed run and a clean saved stage
inside the same workspace. `--file` is mandatory. Execute that file from its
beginning using the parent's working directory; never infer a line number,
extract a continuation point or silently reuse the parent's file. Unsaved
future stages must be resolved by the person before execution.

## Limits

Recovery-required or unknown cleanup is not ready. Preserve original receipts
and user state; do not clear data, kill/reset Stata, delete locks or launch an
extra backend to make progress. KILL requires a separate informed user request
and the matching product recovery procedure; this guide authorizes none.

Host instructions are not an OS write sandbox and install no native
Stop/diff/continue hooks. Codex/Claude use their shell tool with the same CLI;
actual discovery and human interactions on each named host remain pending.
Report execution, physical visibility, replay and task completion separately.
Keep research files, tokens, private receipts and logs out of public commits.
The old rc.7.45 guide and checkers live only in the repository's historical
archive; they are not current runtime instructions.
