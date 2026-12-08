## Unreleased — front-page docs after the v0.2.1 release, 2026-12-09

- Mark runtime v0.2.1 and skill 0.1.0-dev.10 as released in the READMEs and
  AGENTS files, describe the recorded acceptance and its read-only host checks,
  and note that the packaged dev.10 SKILL.md keeps its pre-release wording.
  The skill package, compatibility record and installer are unchanged.

## Unreleased dev.10 candidate pairing, 2026-11-30

- Bind the candidate to runtime commit `88766f0b` and the macOS ARM VSIX
  from Public Release Checks run 46333299888. Installation remains pending
  until the tagged runtime and the required host evidence are verified.

## Unreleased — dev.10 archive README correction, 2026-11-27

- Package the standalone guide README with paths relative to the seven-file
  archive. Keep the repository README, remaining six members and the exact
  0.2.1 candidate binding unchanged. Installation and publication remain pending.
- Add `scripts/package_skill.py --output /absolute/new-package.zip` as the
  reproducible packaging entry; existing output files are preserved.

## 0.1.0-dev.10 — 0.2.1 Stop binding candidate, 2026-11-26

- Explain the separate request and canonical Terminal run IDs, original-workflow
  binding, exact server target check and one-dispatch/no-resend behavior.
- Preserve the dev.9 compatibility record and document its known Stop mismatch;
  earlier successful runs are not relabeled failed or replayed.
- Require exactly runtime 0.2.1 in the compatibility and guide validators. Keep
  compatibility, release tag, platform/host acceptance and installation pending.
- Candidate identity is bound to the reviewed successor's exact commit and
  package hashes; no prior installed build or live acceptance is transferred.
- When the exported skill already carries a compatibility sidecar, installation
  generates its destination copy from the validated record instead of copying
  stale bytes that conflict with exclusive creation. Existing routes stay protected.

## Unreleased — matched 0.2.0 candidate

Record the six-job CI commit and the single GitHub Actions VSIX installed on macOS and Windows. The project-local operating guide includes status, propose-edit and reconcile examples. The formal tag and full acceptance remain pending.

## Unreleased — r9 candidate binding, 2026-11-16

- Bind the cold Cancel fix candidate 814fe04 and its exact bundle/VSIX hashes.
- Keep the release tag, platform/host live acceptance and installation pending.
  Earlier candidate and failed-attempt evidence remain historical.

## Unreleased — candidate identity binding, 2026-11-15

- Record the fixed 0.2.0 candidate commit and bundle/VSIX hashes. The release
  tag, live compatibility and all platform/host acceptance remain pending.
- Clarify the recorded candidate identity in English and Chinese guides; the
  installer still refuses apply and no release/download or live PASS is claimed.
- Skill version remains 0.1.0-dev.9; no skill release or installation is made.

## 0.1.0-dev.9 — ordinary-window 0.2.0 candidate, 2026-11-12

- Current skill and English/Chinese onboarding use the installed
  tools/workbench_agent.py with explicit session/workflow binding, seven public
  commands, at most two ordinary-window sessions, guarded human proposals and
  separate fresh user intent for continue. No host live acceptance is claimed.
- Exact runtime tag/commit/bundle/VSIX pins remain null/pending. Installation
  refuses apply until the supervisor fills the complete compatibility record;
  guide-only checks never report a final runtime PASS.
- Previous rc.7.45 guide, references and compatibility record are preserved in
  archive/rc745 and excluded from current installation/guide checks. Old receipt
  helpers remain for historical evidence, not 0.2.0 workflow validation.
- Candidate CI uses synthetic checks; no invented runtime tag or release URL.
- Custom Code-instance discovery retains the actual user-data/extension
  selectors and never guesses a named default profile. UI transport origin is
  recorded separately from the real operator, so automated clicks cannot serve
  as human Stop/Accept evidence. Exact-build pins remain pending.
- Document the runtimeRoot setting's scope and source precedence, metadata
  checks, explicit-source refusal and existing Windows wrapper remedy. Keep
  workspace trust and actual local environment verification explicit; changing
  settings never rebinds an existing workflow.
- Document optional propose-edit review time from 1 to 900 whole seconds,
  retaining the 120-second default and original proposal expiry/no-retry rules.

## 0.1.0-dev.8 — presentation, agent entry and contract coverage, 2026-11-10

Runtime pairing unchanged: `v0.1.3-rc.7.45` (commit `fa76d6db`, bundle
`f02ae627…`, VSIX `b371bc61…`).

- SKILL.md sections 2, 10 and 11: before changing a `.do` the person already
  has, show the diff and write only after acceptance. Running an agreed stage
  needs no new question; `.do` files the agent creates for its own stages are
  not covered.
- `scripts/runtime_contract_check.py` now also scans every root `README*.md`
  and `AGENTS.md`, compares `runtime.commit` with the runtime checkout's HEAD
  when it is a git checkout, and compares `runtime.vsixSha256` with a file given
  by `--vsix`. Pins it cannot compare are reported in `notChecked`. New tests
  cover a bad option or command that appears only in a translation or AGENTS.md,
  and the commit and VSIX pins.
- README.zh-CN.md and README.zh-TW.md, a three-language switcher, AGENTS.md
  (vendor-neutral entry), and an original icon drawn by `media/make_icon.py`.

## Guidance fixes 2026-11-01 (skill version unchanged, 0.1.0-dev.7)

- Section 1: say where `runtime-compatibility.json` really is. "Two directories
  above this file" holds only for the installed folder itself. On macOS the
  agent opens a symlink to it; on Windows the junctions point at cc-switch's
  plain copies, which do not contain the file (checked 2026-11-01).
- Section 7, window count not 1: check `STATA_WORKBENCH_PROFILE` and
  `STATA_WORKBENCH_PORT` first, then ask the person to keep one window. In the
  2026-10-31/11-01 readability test both a Claude and a Codex reader missed the
  profile/port check.

## 0.1.0-dev.7 — rc.7.45 full refresh, 2026-10-31

Pair the skill with runtime `v0.1.3-rc.7.45` (tag commit `fa76d6db`, bundle
`f02ae627…`, VSIX `b371bc61…`). The `visible-cowork/1` candidate pairing is
retired: rc.7.45 has no co-working ticket route; the agent route is
`tools/shared_stata.py` with one POST.

- SKILL.md rewritten in order of use: who runs the code, a three-minute start on
  macOS and Windows, every client option (checked against argparse), editor
  command ids, Stop and what to check after it, verdicts and exit codes,
  troubleshooting, rc.7.45 known limitations, platform notes, working rules.
- Removed options that rc.7.45 does not have (`--task`, `--control`,
  `--resume-from`) from command examples; `workflow.md` now describes staged work
  as one saved do-file per call.
- New `scripts/rc745_receipt_check.py` re-checks an rc.7.45 receipt offline;
  `completion_check.py` remains for earlier candidate receipts.
- New `scripts/runtime_contract_check.py` (CI): every documented option and
  command must exist in the pinned runtime, pins must match the checkout, and a
  check that inspected nothing fails. CI checks out the runtime at the pinned tag
  and runs on Ubuntu and macOS with Python 3.14.
- `runtime-compatibility.json` schema 2 with runtime tag, commit, bundle and VSIX
  hashes and per-platform results.
- The installer now keeps route backups under `<prefix>/route-backups/<stamp>/`
  instead of next to the route: a `.backup-*` sibling inside a skills folder still
  contains a SKILL.md with this skill's name.

## 0.1.0-dev.6 — cross-platform acceptance guidance, 2026-10-27

Add native Windows/Mac adapter and evidence boundaries, Windows ZIP replacement,
actual bundle-scope and Terminal DOM failures, same-backend cancellation/queue
lessons, and separate upstream reference-build claims. The runtime protocol pair
and its PENDING status are unchanged; this documentation does not replace a live
Workbench or certify a Windows desktop.

## Recovery guide 2026-10-17

Record the three-stage cmux incident: an ad-hoc Codex caller rejected by -67050,
RTK piping interactive stdout/stderr, and remaining helper onboarding. Add the
verified controlling-terminal repair, exact signing requirement syntax, original
session preservation and new Workbench generation checks. Distinguish actual
desktop success from a default Code window and the still-unrestored original
listener. Preserve failed attempts and corrections. Documentation only; no
extension reload, research replay or collaboration-transport change.

## Operating guide 2026-10-01

Honor explicit permission to cover, hide or minimize the bound Workbench window,
with execution and physical visibility reported separately. Add instance isolation,
UI coordination, conditional model output and no-duplicate resume guidance.
Documentation only; keep the pinned runtime/client and existing acceptance limits.

## 0.1.0-dev.5 — 2026-09-26

Add compound result checks and explicit legacy/candidate runtime routing. The candidate protocol remains PENDING; no native Stata runtime upgrade or certification is implied.

# Changelog

## 0.1.0-dev.2 — development, not live certified

- Independent canonical skill with Claude/Codex/.agents route installer.
- Automatic stage execution contract; no per-stage approval prompts.
- Mandatory distinct source/Terminal groups, exact source hashes and backend.
- Separate execution, observed visibility, replay and whole-task claims.
- Pause/resume boundaries: verified completed prefix only; never retry unknowns.
- Preserve installer backups and write-ahead journal; restore on partial failure.
- Independent receipt checks reject echoed commands, absent fields, bool-as-int,
  stale request/run bindings, changed backend/files and visibility interruptions.
- Accept actual leading Stata SMCL style tags without treating an echoed command
  as an executed completion marker.
- Seven synthetic tests. No new runtime installation or live acceptance claimed.
# 0.1.0-dev.3 — candidate only

- Independently bind authored snapshot, prepared compatibility output, archived
  execution bytes, working directory, actual wire command and current-run source
  diagnostics. Temporary runtime files need not survive for archive verification.
- Keep confirmed execution, observed visibility, repeatability and whole-task
  completion separate. Eight synthetic tests pass; live acceptance is pending.
# 0.1.0-dev.4 — candidate only

- Pair with the client's explicit `SCREEN_LOCKED` observation: window count is
  unknown while locked, not zero or permission-denied; no automatic unlock or
  research dispatch. Backend identity and readiness remain separate evidence.
