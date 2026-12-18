# Stata Workbench Shared Session — skill package

This archive contains skill **0.1.0-dev.11** for the Shared Session **0.2.2
candidate** (`build-13`), including the zero-engine 4-tier Stata routing advisor
(`scripts/stata_route_advisor.py`), [Tier-1 mhjung light-mode guardrails](references/mhjung-light-mode-guardrails.md)
and [empirical routing cases](references/empirical-routing-cases.md). The exact runtime commit and bundle/VSIX hashes are recorded in
[runtime-compatibility.json](runtime-compatibility.json). The release tag,
reviewed compatibility, installation and publication remain **pending**.

Start with [SKILL.md](SKILL.md), then read the
[macOS and Windows daily workflow](references/daily-workflow.md) and
[host instructions](references/host-entry.md).
These paths are relative to this extracted package folder.

The selected window's installed extension supplies the Workbench client.
Follow the daily workflow to locate it with that window's actual Code
executable, profile, user-data and extensions-directory selectors. Keep the
selected session and original workflow binding. At most two Stata sessions
may exist; work within each session is serial. Preserve unknown attempts,
and treat Stop, human Accept and a fresh explicit Continue as separate actions.

## Check this package

From the extracted `stata-workbench-shared-session` folder, use Python 3.10
or later to inspect the included compatibility record:

```sh
python3 -B scripts/runtime_compatibility.py --manifest runtime-compatibility.json
```

For this candidate, the expected exit code is **2**, with `manifestValid=true`,
`compatibilityStatus=pending`, `installationAllowed=false`, `pinsVerified=false`
and `runtime.tag` in `pendingFields`. This is a local structure check; it does
not access a running extension or certify live behavior.

## Contents and installation status

The ten files are this README, [LICENSE](LICENSE), [SKILL.md](SKILL.md),
the four references (`daily-workflow.md`, `host-entry.md`,
`mhjung-light-mode-guardrails.md`, `empirical-routing-cases.md`),
[runtime-compatibility.json](runtime-compatibility.json), the included
[compatibility validator](scripts/runtime_compatibility.py) and the offline
[4-tier Stata route advisor](scripts/stata_route_advisor.py).
This is an operating-guide archive. The runtime/VSIX, repository installer,
test suite and full runtime contract checker are supplied separately.

Installation remains pending. Installation and full compatibility validation
belong to the reviewed
[skill source repository](https://github.com/lzhs1995/stata-workbench-shared-session-skill)
and the matching runtime artifacts; this candidate package does not establish
that its changes are published there. Keep original installed skills and
receipts until the release supervisor completes the applicable review.
