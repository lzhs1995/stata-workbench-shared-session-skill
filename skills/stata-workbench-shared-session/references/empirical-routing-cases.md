# Empirical 4-Tier Stata Routing Cases (Benchmarked on Real Multi-Wave Surveys)

This reference grounds the **4-Tier Stata Routing Contract** (`stata_route_advisor.py`) in three real empirical research workflows spanning multi-wave longitudinal family surveys (`CFPS`, `CHARLS`, `CLASS`) and 48-stage reproducible dissertation pipelines.

## Summary of the 4-Tier Routing Matrix

| Tier | Engine / Tool | Empirical Sweet Spot | Hard Escalation Trigger |
| --- | --- | --- | --- |
| **Tier 0** | Stdlib Python binary DTA inspector (`stata_route_advisor.py` / `harmonized_check.py`, **0 engines**) | Instant DTA 117–121 `<release>`, `<K>`, `<N>`, SHA-256 manifest, CSV mapping contract, and scope-card validation (`< 50 ms`, `0 MiB` Stata RAM). | Cannot decode value-label truth tables, extended missing codes (`.a/.d/.r/.u`), `strL` GSO blocks, or `char [crosswave_note]` -> **escalate to Tier 1**. |
| **Tier 1** | **`mhjung0822/stata-mcp 0.15.0`** (Native `StataMP` GUI in isolated scratch `cwd`) | Read-only `< 10`-command frequency/label/sentinel checks (`tab ..., m`, `label list`, `char list`, `< 30,000 ms`, `< 262,144 B`) + `7 ms` busy-state `getHelp` (`~161–241 MiB` RAM). | Any disk write (`save`/`export`/`copy`/`file`), `graph export`, `putdocx`, `log close _all`, duration `>= 30,000 ms` or output `>= 262,144 B` (`256 KiB`), `frame` / `estimates store`, Stop rollback, or `.do` Diff review -> **escalate to Tier 2**. |
| **Tier 2** | **`Stata-Workbench v0.2.2`** (Ordinary VS Code window, `tools/workbench_agent.py`) | Interactive `.do` engineering, multi-frame dyadic joins, `estimates store` modeling, `1.36–1.54 s` warm runs, `110/110` Stop rollback, `64K–2M` & post-`log close _all` logs, macOS PNG/SVG/`putdocx`, and write-only `propose-edit` Diff approval. | Once `.do` pipeline is frozen for unattended full rebuild, `K > 3,000` wide-table batch (`set maxvar 12000`), `set sortseed` multi-process checks, or R/Mplus mixture estimation -> **route to Tier 3**. |
| **Tier 3** | **Headless `stata-mp -b do`** or **R / Mplus** (`clauder-rstudio-workbench` + `mplusautomation-guide`) | Unattended full-pipeline batch rebuilds (`datasignature` after `set linesize 255`), isolated `set sortseed` process-boundary checks, and LPA / LTA / MS-LTA / Monte Carlo APIM estimation. | Interactive debugging of upstream `.dta -> .csv/.dat` tie-breakers or human-reviewed `.do` edits -> **return to Tier 2**. |

---

## Case 1: Zero-Context Cold-Start Survey Harmonization & Identifiability Gate (`CLASS` 2-Wave Smoke)

- **Context**: A fresh zero-context subagent validates a 2-wave longitudinal slice (`2018 & 2020`, `N = 300` balanced respondents, `600` person-waves) with cross-wave item shifts (`F5-19 -> F5-16`), special sentinel code `9` ("no contact needed", `64` person-waves -> `NA` + companion structural indicator), and a 2-wave 4-class mover-stayer LTA (`MS-LTA`) specification check.
- **Optimal 4-Tier Split**:
  1. **Tier 0 (`0` engines)**: Run binary DTA header, mapping contract, scope-card, and SHA-256 checks (`0.18 MB` scratch footprint).
  2. **Tier 1 (`mhjung 0.15.0`, ~15 s)**: When verifying raw Stata value labels (`label list`) and cross-wave sentinel frequencies (`2014` code `6` = `9,396` child slots vs `2016–2023` code `9` = `14,329` child slots) interactively without writing files, Tier 1 inspects the exact labels in `~200 MiB` RAM.
  3. **Tier 3 (R / `mplusautomation-guide`)**: Downstream `T = 2, K = 4, has_G = TRUE` MS-LTA degree-of-freedom check (`19` parameters vs `15` df -> `UNDERIDENTIFIED_T2_MSLTA`, auto-fallback to standard LTA `model.inp`) stays in the R/Mplus toolchain without holding a Stata license.

---

## Case 2: Three-Survey Cross-Validation (`CFPS` · `CHARLS` · `CLASS` Bridge `.dta` & Dyadic Models)

- **Context**: Building and auditing four UTF-8 Stata 118 bridge datasets (`9,121 × 84` couple benchmark; `32,068 × 89` bilateral parents with `4,921` both-alive couples -> `4,624` valid upward-transfer dyads; `21,127 × 34` older-couple child satisfaction; `149,049 × 43` three-survey `60+` mirror) plus 300-DPI figures and a 20-page publication `.docx`/`.pdf` report.
- **Why Tier 1 Alone Fails & How Tier 1 + Tier 2 Complement Each Other**:
  - **S1/S2 Sentinel & Extended-Missing Audit -> Tier 1 (`mhjung 0.15.0`)**: Reconciling official harmonized extended missing codes (`.d/.m/.r`) against structural-zero rules (`4,921 -> 4,624` with `0` discrepancy) is a read-only `< 10`-command `tab` + `label list` query — ideal for Tier 1.
  - **S3–S5 Multi-Frame Dyadic Build, Trial-and-Error Rollback & Publication Graphics -> Tier 2 (`Stata-Workbench v0.2.2`)**:
    - Joining respondent, spouse, and child-slot frames (`frame create` / `frlink`) while testing sample filters benefits directly from Workbench's **`110/110` Stop checkpoint rollback** (aborting a bad join leaves live memory untainted).
    - Exporting named 300-DPI `.png`/`.svg` figures and `putdocx` tables on macOS succeeds cleanly on Workbench (`10/10` embedded images byte-exact, `0` `c(rngstate)` drift), whereas Tier 1 macOS GUI direct PNG hits `r(1)`.
  - **Unattended R/haven + Monte Carlo APIM Batch -> Tier 3**: When the global 2-engine Stata cap is reserved by another window or the estimation stack is pure R (`haven::write_dta(..., version = 118)` + clustered 4-equation covariance Monte Carlo CIs), Tier 3 runs headless with `0` Stata engine contention.

---

## Case 3: 48-Stage Reproducible Dissertation Stata Pipeline (`V4` Isolation & Human-Sovereign `.do` Review)

- **Context**: A 4-chapter, 48-stage longitudinal Stata data-construction pipeline producing `378` outputs and `16` locked downstream model inputs across four survey waves (`30,419` person-waves -> `9,121` dyads / `3,788` balanced FEIS pairs / `7,008` LTA sample).
- **Optimal Lifecycle Split**:
  1. **Interactive Stage Authoring & Auditing -> Tier 2 (`Stata-Workbench v0.2.2`)**:
     - Every `.do` modification goes through `propose-edit` (**write-only VS Code Diff**; `Accept` writes disk bytes without auto-running) followed by single-POST `run` (`0` silent retries) and `reconcile`.
     - Long regression/panel logs (`64K–2M`) and scripts containing `capture log close` / `log close _all` retain every trailing verification marker without `1 MiB` truncation.
  2. **Frozen Full-Chain Deterministic Replay -> Tier 3 (`stata-mp -b do`)**:
     - Once all 48 `.do` stages are signed off in Tier 2, full-chain clean-room reproduction and 5-run `set sortseed` tie-breaker audits execute in isolated headless `stata-mp -b` processes (`set linesize 255` before `datasignature`) so interactive inspection never advances production `c(sortrngstate)`.
