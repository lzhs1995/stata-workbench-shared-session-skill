# Stata Workbench Shared Session — skill package

This archive contains skill **0.1.0-dev.10** for the Shared Session **0.2.1
candidate**. The exact runtime commit and bundle/VSIX hashes are recorded in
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

The seven files are this README, [LICENSE](LICENSE), [SKILL.md](SKILL.md),
the two references linked above, [runtime-compatibility.json](runtime-compatibility.json)
and the included [compatibility validator](scripts/runtime_compatibility.py).
This is an operating-guide archive. The runtime/VSIX, repository installer,
test suite and full runtime contract checker are supplied separately.

Installation remains pending. Installation and full compatibility validation
belong to the reviewed
[skill source repository](https://github.com/lzhs1995/stata-workbench-shared-session-skill)
and the matching runtime artifacts; this candidate package does not establish
that its changes are published there. Keep original installed skills and
receipts until the release supervisor completes the applicable review.
