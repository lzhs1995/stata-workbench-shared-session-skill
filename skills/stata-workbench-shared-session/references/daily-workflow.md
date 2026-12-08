# Daily candidate workflow: macOS and Windows

This guide follows the 0.2.1 candidate's `docs/agent-daily-workflow.md` and
`AGENTS.md`. It documents the interface; the candidate commit and bundle/VSIX
hashes are recorded, while the release tag and actual host/platform compatibility
remain pending. A reviewed local VSIX and its SHA must come from the
release supervisor. No public 0.2.1 release/download URL is asserted. Installing
the extension does not provision or verify the licensed Stata service runtime.

> **Where to type Stata commands / Stata Terminal 位置.** In VS Code, `Stata Terminal` is a
> Webview tab in the editor area at the top. Open it with `Cmd+Shift+C` (Windows:
> `Ctrl+Shift+C`); in a `.do` file, `Cmd+Shift+D` (Windows: `Ctrl+Shift+D`) runs the
> file there. Do not type Stata `do` commands in the OS shell terminal in the bottom panel.
>
> VS Code 的 `Stata Terminal` 是上方编辑器区 Webview 标签页（`Cmd+Shift+C` 或 `.do` 内
> `Cmd+Shift+D`），勿在底部 OS Shell 终端输入 Stata `do` 命令。

## Select this window's runtime source

Use an already trusted local workspace and review its settings before Start.
The extension is disabled in untrusted workspaces and does not support remote
extension hosts. Do not bypass workspace trust to make a proposed runtime path
executable. A path committed by another project is not evidence that its local
Python environment is appropriate for this machine.

`stataMcp.runtimeRoot` selects the environment folder copied for this window;
it is not the path to Python or to the Stata executable. Selection proceeds in
this order:

1. A nonempty `stataMcp.runtimeRoot` value: the first workspace folder's setting,
   then workspace, then user. An explicit empty string at the nearest scope
   cancels inherited setting values and resumes automatic selection below.
2. `MCP_STATA_RUNTIME_ROOT` in the selected MCP server's `env`, then the same
   variable in the VS Code process environment.
3. A standard server command using an absolute virtual-environment Python with
   exactly `-m mcp_stata` (`bin/python3` or `bin/python` on macOS;
   `Scripts/python.exe` on Windows).
4. The managed environment when no server command is configured, or when a
   supported standard uv/uvx launch names mcp-stata.

The managed locations are `~/.local/share/stata-workbench/mcp-stata-1.26.1` on
macOS and `%LOCALAPPDATA%\stata-workbench\mcp-stata-1.26.1` on Windows. These
describe automatic locations, not literal setting values: `runtimeRoot` needs
the verified absolute folder on this machine. It does not expand `~`, shell
variables or `%LOCALAPPDATA%`. In a multi-folder window, this implementation
reads the first workspace folder's settings; changing the active editor does
not select a different runtime source.

Before sizing or copying, the selected source's own Python reports metadata
with a bounded `-I -B` probe; it does not import mcp_stata or start Stata. The
source must be a virtual environment whose prefix matches its folder and whose
own packages include mcp-stata 1.26.1 and mcp 1.x. An explicit missing, relative
or invalid source stops preparation; no alternate environment is tried. Unknown
custom launch commands are refused with `RUNTIME_SOURCE_UNSUPPORTED` instead
of copying a base Python installation.

For an existing Windows MCP wrapper, preserve its configuration and set
`stataMcp.runtimeRoot` in the intended workspace to the already provisioned,
verified environment. If that environment is the managed location above, this
prints JSON for the current machine without changing settings:

```powershell
$WbRuntime = Join-Path $env:LOCALAPPDATA 'stata-workbench\mcp-stata-1.26.1'
if (-not (Test-Path -LiteralPath (Join-Path $WbRuntime 'Scripts\python.exe') -PathType Leaf)) { throw 'Verified Workbench environment is missing; do not guess another path' }
@{ 'stataMcp.runtimeRoot' = $WbRuntime } | ConvertTo-Json
```

File existence alone is not package verification; retain the provisioning and
metadata evidence for the selected folder. Merge the resulting setting into
the intended trusted workspace's settings without replacing its other values
or unsaved edits. For a different verified environment, use its recorded
absolute path rather than substituting an account name. Source errors
`RUNTIME_INVALID`, `RUNTIME_SOURCE_MISSING` and `RUNTIME_SOURCE_INVALID` identify
the rejected input; correct that input before a new Start. Configuration is
read at preparation time, so a corrected setting requires no reinstall. It
does not switch the source of an already prepared session or rebind a workflow.

## Discover installed tools and bind one session

The person installs the reviewed VSIX into the intended ordinary local VS Code
profile, opens the project and manually runs **Stata: Start Shared Session**.
Keep `stataMcp.loadStataOnStartup` false. Do not run Stable and Next together in
that window. Use Code CLI from the intended VS Code installation/profile; check
that its located extension is the intended 0.2.1 build before dispatch. A
missing or ambiguous location is a refusal, not a reason to guess another path.

macOS, Code CLI on PATH, Python 3.10 or later:

```sh
WB_EXTENSION="$(code --locate-extension lzhs1995.stata-workbench-shared-session)"
WB_AGENT="$WB_EXTENSION/tools/workbench_agent.py"
test -f "$WB_AGENT" || { printf '%s\n' 'Matching Workbench agent tool not found'; exit 1; }
python3 -B "$WB_AGENT" sessions
python3 -B "$WB_AGENT" status --session SESSION_ID
```

Windows PowerShell, configured Python (not the Microsoft Store alias):

```powershell
$WbPython = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python314\python.exe'
$WbExtension = (code --locate-extension lzhs1995.stata-workbench-shared-session).Trim()
if ($LASTEXITCODE -ne 0 -or -not $WbExtension) { throw 'Workbench extension location unavailable' }
$WbAgent = Join-Path $WbExtension 'tools\workbench_agent.py'
if (-not (Test-Path $WbPython) -or -not (Test-Path $WbAgent)) { throw 'Check Python and the installed Workbench path' }
& $WbPython -B $WbAgent sessions
& $WbPython -B $WbAgent status --session SESSION_ID
```

The examples above use the installation's default user-data and extensions
directories. For an existing custom instance, obtain its actual Code executable,
user-data directory and extensions directory from that instance's launch
arguments before locating the extension. Preserve those selectors together;
do not replace them with the shell's default profile. Substitute the verified
paths below, then set the agent path and check it as above:

```sh
WB_EXTENSION="$(/absolute/path/to/code --user-data-dir /absolute/code-user-data --extensions-dir /absolute/code-extensions --locate-extension lzhs1995.stata-workbench-shared-session)"
WB_AGENT="$WB_EXTENSION/tools/workbench_agent.py"
test -f "$WB_AGENT" || { printf '%s\n' 'Matching Workbench agent tool not found'; exit 1; }
```

```powershell
$WbExtension = (& 'C:\absolute\Code.exe' --user-data-dir 'C:\absolute\code-user-data' --extensions-dir 'C:\absolute\code-extensions' --locate-extension lzhs1995.stata-workbench-shared-session).Trim()
if ($LASTEXITCODE -ne 0 -or -not $WbExtension) { throw 'Workbench extension location unavailable' }
$WbAgent = Join-Path $WbExtension 'tools\workbench_agent.py'
if (-not (Test-Path $WbAgent)) { throw 'Check the selected instance and installed Workbench path' }
```

Add `--profile` only for a verified existing named profile; do not invent a
profile named "default" for the instance's built-in default profile. A location
result is not proof that the running extension host loaded those bytes. Verify
the selected window's extension identity/version and runtime binding before
dispatch. Discovery does not require reloading or closing a window, and must
not discard its unsaved editors.

Replace SESSION_ID with the exact sessionId matching the person's window and
workspace. The selected window owns its private runtime/port; **at most two**
Stata sessions may exist, including two windows of the same profile. Work in
one session is serial. Never pick a different session to bypass busy, lost,
identity mismatch or recovery-required state.

Default registry root: `~/.stata-workbench`, or absolute `STATA_WORKBENCH_HOME`.
VS Code and the agent shell must inherit the same value. Clear a legacy
`STATA_WORKBENCH_NEXT_HOME`. A global option before the command can select the
existing registry; it creates no window or session:

```sh
python3 -B "$WB_AGENT" --state-root /abs/workbench-state sessions
```

## Run and observe once

Use an existing cwd, a saved file inside the selected window's workspace and a
new workflow directory. These example absolute paths must be replaced:

```sh
python3 -B "$WB_AGENT" run --session SESSION_ID --file /abs/project/stage01.do --cwd /abs/project --workflow-dir /abs/receipts/stage01 --agent-name Codex
python3 -B "$WB_AGENT" status --workflow /abs/receipts/stage01
python3 -B "$WB_AGENT" reconcile --workflow /abs/receipts/stage01
```

For Claude Code, use `--agent-name 'Claude Code'`. PowerShell takes the same
arguments after `& $WbPython -B $WbAgent` with absolute Windows paths:

```powershell
& $WbPython -B $WbAgent run --session SESSION_ID --file 'C:\project\stage01.do' --cwd 'C:\project' --workflow-dir 'C:\receipts\stage01' --agent-name 'Claude Code'
& $WbPython -B $WbAgent reconcile --workflow 'C:\receipts\stage01'
```

The run command starts a detached local worker and returns so the host can
observe and receive Stop instructions. It can warm up the selected backend.
Keep the returned workflow path. Status with a workflow reads local worker and
receipt state; it is not a live output stream. Reconcile also observes the same
authenticated session and original run binding; it never executes code.

Query exit 0 is not execution PASS. Inspect the original receipt verdict:

| Original receipt/state | Action |
| --- | --- |
| `PASS_VISIBLE_SHARED_RUN` | Inspect the actual outputs and deliverables; this does not certify visibility or statistical correctness |
| `EXECUTION_UNCONFIRMED_NO_RETRY` | Observe the original workflow; never resend or start a replacement |
| `STATA_ERROR_CONFIRMED` | Inspect stataRc, error and partial effects before further authorized work |
| `STOPPED_NO_RETRY` | Keep the pause; no automatic continuation |
| `REFUSED_NOT_DISPATCHED` | Inspect reasonCode/retryability; do not bypass the target or Stop |

A quiet window or missing event is not proof of completion or no execution.
Source paths from another computer need explicit `stataMcp.sourcePathMappings`
in the receiving window's selected source folder configuration. Never guess a
replacement account or research path, and preserve original saved source bytes.

## Stop the original workflow

```sh
python3 -B "$WB_AGENT" stop --workflow /abs/receipts/stage01 --user-action 'stop it'
python3 -B "$WB_AGENT" reconcile --workflow /abs/receipts/stage01
```

Stop binds the original session, generation and active run ID. The HTTP
request ID stays in the workflow reservation under historical field `runId`;
`status.requestId` must equal that original ID. The canonical Terminal
`status.runId` may differ and is the actual Stop target. The 0.2.1 client
requires a busy original workflow, exact request binding and a valid current
run ID before creating its one dispatch claim. The server checks the current
session, generation, busy state and canonical run ID again. A changed target,
missing request binding or malformed run ID is refused. Keep both recorded IDs;
never modify the old reservation, bypass the CLI or infer completion from idle.

Historical dev.9/0.2.0 candidate `1e7e0412` compared the two ID roles directly,
so an active original workflow could remain `stop-pending-original-run`. Its
receipts and installed files remain historical; repeated pending status does
not prove a new request is safe. Verify the selected installed build before
using successor behavior. No live Stop or human acceptance is inferred from
the isolated fix review.

Stop returns
before restoration finishes; observe until the original receipt confirms the
pause/restored checkpoint and readiness. Earlier external file writes are not
undone. Native host cancellation is not a Workbench Stop, and the durable
worker can outlive it. Keep the runtime's reported transport origin: the UI
route may report `person`, and the CLI reports `api`. Separately record whether
the operator was the person or automation. An automated click on the real UI
is not a human Stop or Accept, even if the runtime labels it `person`.

For `stop-pending-original-run`, intent is already durable and prevents a
not-yet-submitted run. If submission was racing, observe the same workflow and
call Stop again once its original run is visible; a durable claim permits at
most one actual Stop dispatch. If that response is lost, only reconcile. No
new run, execution retry or automatic resume is permitted.

## Propose, accept, then wait for a separate continuation instruction

Write proposed text to a separate file or supply stdin. Never directly edit the
original `.do`, `.ado` or `.mata` to prepare a proposal:

```sh
python3 -B "$WB_AGENT" propose-edit --workflow /abs/receipts/stage01 --content-file /abs/proposals/stage01-proposed.txt --reason 'Apply the requested model change' --review-timeout 900
python3 -B "$WB_AGENT" reconcile --workflow /abs/receipts/stage01 --proposal-id RETURNED_PROPOSAL_ID
```

The proposal targets the workflow's original source; it has no separate file
selector. The person sees an immutable readonly diff and may Accept or Reject.
The gate checks dirty buffer, document version, file SHA, workspace realpath
and session generation; it keeps the original snapshot and serializes final
checks/writes per target. A changed or unsaved source must be resolved by the
person, then proposed again. Default expiry is 120 seconds; optional
`--review-timeout` accepts whole seconds from 1 through 900. The example gives
the person fifteen minutes. This duration is fixed in the original request;
polling does not renew it, and expired Accept has no effect. A confirmed
expired proposal requires a fresh proposal with a new ID; never resend an
unknown original request to extend its review window.
Identical repeated proposal IDs return their original state;
different bytes under the same ID are refused. If the response is lost, read
the durable ID under the workflow's proposals directory and reconcile by that
ID. Restart invalidates pending proposals. Interrupted writes are unknown,
never automatically replayed or declared accepted.

**Accept writes only. Stop and Accept never authorize execution.** A fresh user
instruction must explicitly select the next clean, saved stage:

```sh
python3 -B "$WB_AGENT" continue --workflow /abs/receipts/stage01 --file /abs/project/stage03.do --workflow-dir /abs/receipts/stage03-continued --user-action 'Continue only the saved stage03.do'
```

Continue needs confirmed pause, the same restored generation and ready session,
no intervening completed run and a clean selected file in that window's
workspace. It rereads document version and bytes, and creates a new workflow
with its own source SHA linked to the parent. It runs only the selected file
from its beginning with the parent's cwd. The parent file may be chosen only
explicitly; there is no default old file or inferred line-number continuation.
For a multi-stage task, reconcile each stage before selecting the next saved
file. Never run an older disk copy while the person has an unsaved future stage.
