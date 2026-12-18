# Agent entry — Shared Session 0.2.2 candidate & 4-Tier Stata Routing

English | [简体中文](AGENTS.zh-CN.md)

Read [SKILL.md](skills/stata-workbench-shared-session/SKILL.md) first (including
Step 0's offline 4-tier routing funnel `scripts/stata_route_advisor.py`), then the
[daily workflow](skills/stata-workbench-shared-session/references/daily-workflow.md),
[Tier-1 mhjung light-mode guardrails](skills/stata-workbench-shared-session/references/mhjung-light-mode-guardrails.md),
[empirical routing cases](skills/stata-workbench-shared-session/references/empirical-routing-cases.md),
and [host instructions](skills/stata-workbench-shared-session/references/host-entry.md).
This is skill 0.1.0-dev.11 with the exact 0.2.2 (`build-13`) candidate commit and
bundle/VSIX hashes recorded. The release tag and full multi-host live compatibility
remain pending. Check `runtime-compatibility.json`; the installer refuses apply
while compatibility is pending.

Use `code --locate-extension lzhs1995.stata-workbench-shared-session` to find the
installed `tools/workbench_agent.py`. Do not clone an old tag to obtain the daily
client. The person manually starts the intended ordinary window; startup stays
off by default. Max two sessions, including two windows in one profile. Select
an exact sessionId after sessions/status; preserve that binding in its workflow.

Use the seven commands sessions/status/run/stop/propose-edit/reconcile/continue.
Run returns a durable workflow; keep it and reconcile the original receipt.
Unknown execution is never retried. A native host cancellation is not Stop.
Dirty/version/SHA/diff gates protect source proposals; only human Accept writes.
Accept does not execute. After Stop, require fresh user intent plus an explicitly
selected saved file for continue. Host policy is not an OS write sandbox.

Current instructions apply equally to shell-capable hosts; no native hooks or
unverified host discovery are claimed. The rc.7.45 reading tests and old product
results belong to [the archive](archive/rc745/README.md), not this candidate.

## Repository changes

Keep skill releases in the existing 0.1.0-dev.N sequence; update the changelog.
Use synthetic fixtures only. Current guide/compatibility checks:

```sh
python3 -B -m unittest discover -s tests -p 'test_daily_*.py' -v
python3 -B -m unittest discover -s tests -p 'test_install.py' -v
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/candidate --guide-only
```

Guide-only success proves documented parser examples, not final runtime pins.
The full checker requires exact runtime/VSIX inputs and supervisor-filled pins.
Never put research data, private receipts, tokens, workstation paths or personal
account identities in public changes. Use the repository's public noreply Git
identity. Preserve original installed skills and historical evidence.
