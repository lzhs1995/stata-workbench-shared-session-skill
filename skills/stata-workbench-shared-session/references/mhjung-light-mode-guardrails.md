# Light Mode Guardrails for `mhjung0822/stata-mcp` (Tier 1)

This reference defines the exact safety contract when `stata_route_advisor.py` selects **`TIER_1` (`mhjung0822-stata-mcp-0.15.0`)** for fast read-only interactive inspection inside Stata's native desktop GUI (`StataMP.app` / `StataMP-64.exe`).

> **Zero Binary Redistribution Policy**: This skill repository is MIT-licensed open documentation and stdlib Python tooling. It contains **zero** binaries, code, or proprietary HelpDB files from `mhjung0822/stata-mcp` (`NOASSERTION`, closed-source binary distribution). If the user has not installed `mhjung0822/stata-mcp` locally, `stata_route_advisor.py` automatically falls back to **`TIER_2` (`Stata-Workbench v0.2.2`)**.

## When Tier 1 Wins (Empirically Benchmarked on StataNow 19.5 MP)

Across the 30-payload live benchmark (`OBJECTIVE-COMPARISON-2026-12.md`), `mhjung0822/stata-mcp 0.15.0` holds four verified advantages for quick daily exploration:

1. **Native Stata Desktop GUI**: Researchers who prefer Stata's native Variables Manager and native Command/Results window can watch commands run directly there.
2. **Low Host RAM Overhead**: `~161–241 MiB` total bridge + Stata RSS (vs `~1.1–1.32 GiB` for a full VS Code + Extension Host + Webview + private `mcp-stata` environment).
3. **Busy-State Offline Help**: `getHelp` responds in `7–128 ms` even while Stata is executing another command.
4. **Compact Metadata Queries**: `getStataInfo` (`~5.2 ms`) and `graph_meta_put` (`596 B` JSON summary) avoid echoing long logs.

## Six Hard Safety Guardrails (One-Vote Veto -> Escalate to Tier 2 Workbench)

Because `mhjung0822/stata-mcp 0.15.0` injects commands into the live native Stata GUI without a pre-run state checkpoint or VS Code Diff gate, **every Tier 1 call MUST obey all six guardrails below**. Violating any single item requires immediate escalation to **`TIER_2` (`Stata-Workbench v0.2.2`)**:

1. **Read-Only Memory & Disk (`0` Saves / Exports)**:
   - Never run `save`, `saveold`, `export`, `putdocx`, `putexcel`, `outfile`, or `file write` in Tier 1.
   - Always launch or `cd` into an **isolated scratch directory** (for example `/tmp/stata_tier1_ro_<timestamp>` or a task's dedicated `00_probe/` folder) — never run inside raw survey folders or frozen deliverable folders.
2. **No `log close _all` (`0` Silent Tail Drops)**:
   - In live testing (`S4e`), running `log close _all` inside `mhjung 0.15.0` disconnects its temporary capture log and silently drops subsequent output while returning `rc = 0`. Any script containing `log close _all` must run on **Tier 2 (`Stata-Workbench v0.2.2`)**, which preserves `100%` of post-`log close _all` output via dual-channel `sfi` + marker capture.
3. **Output `< 256 KiB` (`< 262,144` UTF-8 bytes) and Duration `< 30 s` (`< 30,000` ms) Hard Ceiling**:
   - `mhjung 0.15.0` enforces a `1 MiB` local HTTP bridge body cap (`BRIDGE_LIMIT_1MIB` in `S4a` `1M`/`2M` payloads) and has no transactional Stop rollback. Keep Tier 1 single-request upper bounds strictly below `262,144` UTF-8 bytes (`256 KiB`) and `30,000` ms (`30 s`) by using `tab ..., missing`, `summarize`, `codebook, compact`, or `list ... in 1/20`. Any step reaching `>= 262,144` B or `>= 30,000` ms (or with unknown upper bounds) escalates automatically to **Tier 2**.
4. **No macOS GUI Direct PNG Export (`r(1)` Trap)**:
   - Calling `graph export "fig.png"` directly inside an attached macOS native Stata GUI session can trigger `r(1)` or window-focus side effects (`S5`). Route all named `graph export` (`PNG`/`SVG`) and `putdocx` image-embedding jobs to **Tier 2 (`Stata-Workbench v0.2.2`)**, verified across `8` `.docx` / `10` byte-exact embedded figures and multi-space paths.
5. **No Multi-Step `e()` / `estimates store` Chains Across `llm push`**:
   - Default `llm push` injection can clear or overwrite `e()` / `_rc` across turns. Whenever an agent must chain `regress` -> `estimates store` -> `esttab` / `margins` / `lincom` or build multi-frame (`frame create` / `frlink`) joins, escalate to **Tier 2**.
6. **Zero Transactional `Stop` Rollback Awareness**:
   - Sending MCP `notifications/cancelled` in `mhjung 0.15.0` does **not** roll back partially mutated variables, macros, frames, or `c(rngstate)`. Any exploratory transformation (`merge`, `reshape`, `collapse`, `replace`, trial loops) where the researcher might click `Stop` mid-run belongs on **Tier 2 (`Stata-Workbench v0.2.2`)**, which guarantees **`110/110` byte-identical checkpoint restoration** and locks `STOPPED_NO_RETRY`.

## Global Engine Cap Reminder

Both Tier 1 (`mhjung`) and Tier 2 (`Stata-Workbench`) hold a live Stata engine license/process. Never exceed **2 concurrent live Stata engines** across the user's workstation(s). Close idle Tier 1 scratch GUI sessions before launching a Tier 2 or Tier 3 multi-window workflow.
