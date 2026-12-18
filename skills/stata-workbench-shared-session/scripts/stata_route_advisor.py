#!/usr/bin/env python3
"""Deterministic 4-Tier Stata Routing Advisor (stdlib Python 3.10+, 0 engines started).

Classifies any Stata / .dta workflow step, optional .do script, and optional .dta header into:
  - TIER_0: Pure stdlib Python binary DTA 117-121 header / checksum / mapping / gate audit (0 Stata engines).
  - TIER_1: Daily read-only light exploration on mhjung0822/stata-mcp 0.15.0 (native StataMP GUI, 6 hard guardrails,
            explicit prefix/command/subcommand/option side-effect free allowlist, and conservative upper bounds
            < 30,000 ms and < 262,144 UTF-8 bytes; unknown bounds or equality escalate to TIER_2).
  - TIER_2: Transactional heavy .do engineering on Stata-Workbench v0.2.2 (110/110 Stop rollback, PNG/SVG/putdocx,
            64K-2M & post-log-close logs, multi-frame / estimates store, propose-edit write-only Diff gate).
  - TIER_3: Frozen unattended headless `stata-mp -b do`, multi-process `set sortseed` replays, `set maxvar >= 3000`
            wide batch runs, or downstream R / Mplus pipelines (`clauder-rstudio-workbench` + `mplusautomation-guide`).

Note: CLI flags deliberately avoid `--task` because `--task` is marked `historical` in
`scripts/known_external_flags.json` of `stata-workbench-shared-session-skill`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import sys
from typing import Any


RULESET_VERSION = "stata-dual-tool-route-advice/1.3"
HARD_GLOBAL_ENGINE_CAP = 2
TIER1_MAX_DURATION_MS_EXCLUSIVE = 30_000
TIER1_MAX_OUTPUT_BYTES_EXCLUSIVE = 262_144

DTA_XML_RE = re.compile(rb"<stata_dta><header><release>(\d{3})</release>")
GSO_STRL_RE = re.compile(rb"<strls>(?!\s*</strls>)")
# Lowercase Stata extended missing tokens `.a` .. `.z`, excluding file extensions like `foo.dta` or version numbers `0.2.2`.
EXTENDED_MISSING_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_.-])\.[a-z](?![A-Za-z0-9_.])")

PREFIX_WORD_RE = re.compile(
    r"^(?:capture|cap|capt|captu|captur|quietly|qui|quie|quiet|quietl|noisily|noi|nois|noisi|noisil)(?:\s*:\s*|\s+)",
    re.IGNORECASE,
)
PREFIX_VERSION_COLON_RE = re.compile(r"^version\s+\d+(?:\.\d+)?\s*:\s*", re.IGNORECASE)
# `bysort` / `bys` and `by ..., sort:` mutate live row order in memory; only unsorted `by varlist [, rc0]:` is read-only.
PREFIX_BYSORT_COLON_RE = re.compile(r"^bys(?:o|or|ort)?\s+[^:]+\s*:\s*", re.IGNORECASE)
PREFIX_BY_SORT_OPT_COLON_RE = re.compile(r"^by\s+[^:,]+,\s*[^:]*\bs(?:o|or|ort)?\b[^:]*:\s*", re.IGNORECASE)
PREFIX_BY_READONLY_COLON_RE = re.compile(r"^by\s+[^:,]+(?:,\s*rc0)?\s*:\s*", re.IGNORECASE)
PREFIX_BY_OTHER_OPT_COLON_RE = re.compile(r"^by\s+[^:]+\s*:\s*", re.IGNORECASE)
PREFIX_FRAME_COLON_RE = re.compile(r"^frames?\s+[A-Za-z_]\w*\s*:\s*", re.IGNORECASE)
PREFIX_ESTIMATION_COLON_RE = re.compile(
    r"^(?:collect|xi|svy|mi\s+est(?:imate)?|bootstrap|bs|jackknife|jk|simulate|permute|statsby|rolling)(?:\s+[^:]*)?\s*:\s*",
    re.IGNORECASE,
)
PREFIX_GENERIC_COLON_RE = re.compile(r"^(?!merge\b)[A-Za-z_]\w*(?:\s+[^:]*)?\s*:\s*", re.IGNORECASE)

SET_SORTSEED_RE = re.compile(r"^set\s+sortseed\b", re.IGNORECASE)
SET_MAXVAR_RE = re.compile(r"^set\s+maxvar\s+(\d+)\b", re.IGNORECASE)

DYNAMIC_EXEC_RE = re.compile(
    r"^(?:do|ru|run|include|mata|mata:|python|python:|shell|winexec|javacall|plugin)\b|^!",
    re.IGNORECASE,
)
GRAPH_EXPORT_RE = re.compile(r"^graph\s+export\b", re.IGNORECASE)
GRAPH_CMD_RE = re.compile(
    r"^(?:graph\s+(?!save\b)|twoway\b|tw\b|scatter\b|line\b|connected\b|area\b|bar\b|hbar\b|dot\b|dropline\b|"
    r"spike\b|rcap\b|rspike\b|rarea\b|rbar\b|lfit\b|qfit\b|fpfit\b|lowess\b|lpoly\b|histogram\b|hist\b|"
    r"kdensity\b|symplot\b|quantile\b|qqplot\b|qnorm\b|pnorm\b|avplot\b|avplots\b|cprplot\b|rvfplot\b|box\b|hbox\b|pie\b)",
    re.IGNORECASE,
)
PUTDOCX_RE = re.compile(r"^(?:putdocx|putexcel|putpdf|p_tdocx|dyndoc|markdown|html2docx|docx2pdf)\b", re.IGNORECASE)
DISK_WRITE_RE = re.compile(
    r"^(?:save|saveold|export|outfile|outsheet|xmlsave|copy|erase|rm|mkdir|rmdir|translate|zipfile|unzipfile|"
    r"file|postfile|post|postclose|ster|serset)\b|^graph\s+save\b|^est(?:imates)?\s+save\b|^label\s+save\b",
    re.IGNORECASE,
)
LOG_OR_SESSION_RE = re.compile(
    r"^(?:log|cmdlog|discard|clear|cls|cd|set|program|adopath|net|ssc|sysdir)\b|"
    r"^(?:macro|scalar|matrix|constraint)\s+drop\b",
    re.IGNORECASE,
)
FRAME_OPS_RE = re.compile(r"^(?:frames?|frlink|frget)\b|\bfrlink\b|\bfrget\b", re.IGNORECASE)
# Includes e-class summary estimators (`mean`, `proportion`, `ratio`, `total`, `pwmean`) that overwrite active `e(b)` and `e(V)`.
ESTIMATES_OR_MODEL_RE = re.compile(
    r"^(?:est(?:imates)?\s+(?:sto(?:re)?|res(?:tore)?|tab(?:le)?|stats|save|use|clear|dir|drop|replay|title|notes)|"
    r"eststo|esttab|estout|coefplot|margins|marginsplot|lincom|nlcom|test|testparm|lrtest|hausman|predict|predictnl|"
    r"mean|prop(?:o|or|ort|orti|ortio|ortion)?|ratio|total|pwmean|"
    r"regress|reg|logit|probit|ologit|oprobit|mlogit|poisson|nbreg|glm|areg|xtreg|xtlogit|reghdfe|ivreghdfe|"
    r"ivregress|ivreg2|sem|gsem|mixed|melogit|stcox|anova|manova|factor|pca|cluster|collect)\b",
    re.IGNORECASE,
)
MEMORY_MUTATION_RE = re.compile(
    r"^(?:drop|keep|gen|ge|gener|genera|generat|generate|egen|replace|recode|ren|rena|renam|rename|clonevar|"
    r"merge|append|joinby|cross|collapse|contract|reshape|expand|fillin|stack|separate|encode|decode|"
    r"destring|tostring|mvencode|mvdecode|order|aorder|sort|gsort|xtset|tsset|svyset|stset|mi|compress|"
    r"input|insobs|edit|import|infile|insheet|infix|odbc|jdbc|preserve|restore|snapshot|tempfile|tempvar|tempname|"
    r"local|global|scalar(?!\s+(?:l|li|lis|list|d|di|dir)\b)|matrix(?!\s+(?:l|li|lis|list|d|di|dir)\b)|"
    r"foreach|forv|forval|forvalu|forvalue|forvalues|while|if)\b|"
    r"^duplicates\s+(?:drop|tag)\b|"
    r"^datasig(?:n|na|nat|natu|natur|nature)?\s+(?:set|clear)\b|"
    r"^(?:ereturn|return|sreturn)\s+(?:clear|post|repost|local|scalar|matrix|add)\b|"
    r"^label\s+(?:def|defi|defin|define|val|valu|value|values|var|vari|varia|variab|variabl|variable|data|drop|copy)\b|"
    r"^char\s+(?!list\b)|"
    r"^notes\s*(?::|\s+(?:add|drop|replace|renumber|_fetch)\b)",
    re.IGNORECASE,
)

# Explicit Tier-1 read-only command allowlist (evaluated AFTER option & subcommand side-effect guards)
TIER1_READONLY_MAIN_RES = (
    re.compile(r"^(?:use|sysuse)\b", re.IGNORECASE),
    re.compile(r"^(?:count|cou|coun)\b", re.IGNORECASE),
    re.compile(
        r"^(?:d|de|des|desc|descr|descri|describ|describe|ds|lookfor|codebook|inspect|isid|assert|"
        r"about|pwd|dir|ls|type|checksum|which|help|chelp|search)\b",
        re.IGNORECASE,
    ),
    re.compile(r"^(?:su|sum|summ|summa|summar|summari|summariz|summarize)\b", re.IGNORECASE),
    re.compile(r"^(?:ta|tab|tabu|tabul|tabula|tabulat|tabulate|tab1|tab2|table|tabstat)\b", re.IGNORECASE),
    re.compile(r"^(?:l|li|lis|list|br|bro|brow|brows|browse)\b", re.IGNORECASE),
    re.compile(r"^(?:di|dis|disp|displ|displa|display)\b", re.IGNORECASE),
    re.compile(r"^(?:q|qu|que|quer|query)\b", re.IGNORECASE),
    re.compile(
        r"^(?:pwcorr|cor|corr|corre|correl|correla|correlat|correlate|means|ameans|ci|cii|centile|lv|stem)\b",
        re.IGNORECASE,
    ),
    re.compile(r"^(?:la|lab|labe|label)\s+(?:l|li|lis|list|dir)\b", re.IGNORECASE),
    re.compile(r"^char\s+list\b", re.IGNORECASE),
    re.compile(r"^notes(?:\s+(?:l|li|lis|list|search|_dir|_count)\b.*)?$", re.IGNORECASE),
    re.compile(
        r"^duplicates\s+(?:r|re|rep|repo|repor|report|l|li|lis|list|e|ex|exa|exam|examp|exampl|example|examples)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"^(?:c|cre|cret|cretu|cretur|creturn|e|ere|eret|eretu|eretur|ereturn|ret|retu|retur|return|sret|sretu|sretur|sreturn)\s+list\b",
        re.IGNORECASE,
    ),
    re.compile(r"^(?:macro|scalar|sca|scal|scala|mat|matr|matri|matrix)\s+(?:l|li|lis|list|d|di|dir)\b", re.IGNORECASE),
    re.compile(
        r"^datasig(?:n|na|nat|natu|natur|nature)?(?:\s+(?:rep|repo|repor|report|conf|confi|confir|confirm)(?:\s+using\s+\S+)?)?\s*$",
        re.IGNORECASE,
    ),
    re.compile(r"^version\s+\d+(?:\.\d+)?\s*$", re.IGNORECASE),
)

OPTION_DISK_WRITE_RE = re.compile(r"\b(?:saving\s*\(|export\s*\(|replace\b|append\b)", re.IGNORECASE)
OPTION_MEMORY_MUTATION_RE = re.compile(
    r"\bg(?:e|en|ene|ener|enera|enerat|enerate)?\s*\("
    r"|\bg(?:e|en|ene|ener|enera|enerat|enerate)\b"
    r"|\bso(?:r|rt)?\b"
    r"|\b(?:matcell|matrow|matcol|name|into)\s*\(",
    re.IGNORECASE,
)

TIER3_INTENT_KEYWORDS = (
    "stata-mp -b",
    "headless batch",
    "unattended full rebuild",
    "无人值守全量重跑",
    "冻结单入口",
    "sortseed",
    "mplus",
    "mplusautomation",
    "ms-lta",
    "lta",
    "lpa",
)

TIER2_INTENT_KEYWORDS = (
    "propose-edit",
    "diff review",
    "diff 审阅",
    "stop rollback",
    "事务回滚",
    "110/110",
    "putdocx",
    "putexcel",
    "graph export",
    "导出图",
    "png",
    "log close",
    "长日志",
    "estimates store",
    "est sto",
    "esttab",
    "frame ",
    "多帧",
    "save ",
    "保存",
    "导出",
    "export ",
    "merge ",
    "合并",
    "reshape",
    "collapse",
    "清洗构建",
)

TIER0_ONLY_KEYWORDS = (
    "header",
    "表头",
    "sha256",
    "checksum",
    "scope-card",
    "范围卡",
    "mapping",
    "harmonized_check",
    "gates",
)

TIER0_ESCALATION_KEYWORDS = (
    "label list",
    "值标签",
    "value label",
    "sentinel",
    "哨兵",
    "特殊码",
    "extended missing",
    "扩展缺失",
    "strl",
    "char list",
    "crosswave_note",
    "tab ",
    "tabulate",
    "summarize",
    "regress",
    "gethelp",
    "isid",
    "primary key",
    "primary keys",
    "unique key",
    "unique keys",
    "value labels",
    "missing rates",
    "uniqueness",
    "unique",
    "主键",
    "唯一",
    "duplicate",
    "重复",
    "频数",
    "频率",
    "frequency",
    "frequencies",
    "观测",
    "observation",
    "row ",
    "rows",
    "个案",
    "漏斗",
    "funnel",
    "missing rate",
    "缺失率",
)

TIER1_READONLY_INTENT_KEYWORDS = (
    "browse",
    "count",
    "describe",
    "codebook",
    "inspect",
    "summarize",
    "summary",
    "tab",
    "tabulate",
    "frequency",
    "frequencies",
    "频数",
    "频率",
    "list",
    "label",
    "标签",
    "sentinel",
    "哨兵",
    "特殊码",
    "missing",
    "缺失",
    "strl",
    "char",
    "isid",
    "unique",
    "uniqueness",
    "primary key",
    "主键",
    "唯一",
    "duplicate",
    "重复",
    "help",
    "gethelp",
    "lookfor",
    "quick ",
    "read-only",
    "readonly",
    "只读",
    "查看",
    "快查",
    "探查",
    "核查",
    "检查",
)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file_stream(path: Path, chunk_size: int = 1_048_576) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _validate_int_field(val: Any, *, allow_zero: bool = True) -> tuple[int | None, bool]:
    if val is None:
        return None, True
    if isinstance(val, bool) or not isinstance(val, int):
        return None, False
    if allow_zero and val < 0:
        return None, False
    if not allow_zero and val <= 0:
        return None, False
    return val, True


def _strip_nested_block_comments_inline(s: str) -> str:
    out: list[str] = []
    i = 0
    n = len(s)
    depth = 0
    while i < n:
        if s[i : i + 2] == "/*":
            depth += 1
            i += 2
            continue
        if depth > 0 and s[i : i + 2] == "*/":
            depth -= 1
            i += 2
            if depth == 0:
                out.append(" ")
            continue
        if depth == 0:
            out.append(s[i])
        i += 1
    return "".join(out)


def _split_cmd_and_options(core: str) -> tuple[str, str]:
    """Split a single Stata command at its first top-level comma (parenthesis depth 0)."""
    depth = 0
    for idx, ch in enumerate(core):
        if ch == "(":
            depth += 1
        elif ch == ")" and depth > 0:
            depth -= 1
        elif ch == "," and depth == 0:
            return core[:idx].strip(), core[idx + 1 :].strip()
    return core.strip(), ""


def inspect_dta_header(dta_path: Path) -> dict[str, Any]:
    """Read-only inspection of the first & tail bytes of a Stata .dta file (0 engines)."""
    info: dict[str, Any] = {
        "exists": dta_path.is_file(),
        "size_bytes": 0,
        "release": None,
        "nvar": None,
        "nobs": None,
        "has_nonempty_strl_hint": False,
        "value_label_definitions_checked": False,
        "observation_rows_decoded": False,
    }
    if not info["exists"]:
        return info
    st = dta_path.stat()
    info["size_bytes"] = st.st_size
    with dta_path.open("rb") as fh:
        head = fh.read(4096)
        m = DTA_XML_RE.search(head)
        if m:
            info["release"] = int(m.group(1))
            bo_m = re.search(rb"<byteorder>(LSF|MSF)</byteorder>", head)
            endian = "<" if (not bo_m or bo_m.group(1) == b"LSF") else ">"
            k_m = re.search(rb"<K>(..|....)</K>", head, re.DOTALL)
            if k_m:
                raw_k = k_m.group(1)
                if len(raw_k) == 2:
                    info["nvar"] = struct.unpack(endian + "H", raw_k)[0]
                elif len(raw_k) == 4:
                    info["nvar"] = struct.unpack(endian + "I", raw_k)[0]
            n_m = re.search(rb"<N>(....|........)</N>", head, re.DOTALL)
            if n_m:
                raw_n = n_m.group(1)
                if len(raw_n) == 4:
                    info["nobs"] = struct.unpack(endian + "I", raw_n)[0]
                elif len(raw_n) == 8:
                    info["nobs"] = struct.unpack(endian + "Q", raw_n)[0]
            if st.st_size > 4096:
                fh.seek(max(0, st.st_size - 65536))
                tail = fh.read(65536)
            else:
                tail = head
            if GSO_STRL_RE.search(head) or GSO_STRL_RE.search(tail):
                info["has_nonempty_strl_hint"] = True
        elif head and head[0] in (113, 114, 115):
            info["release"] = head[0]
    return info


def tokenize_stata_statements_with_diagnostics(do_text: str) -> tuple[list[tuple[int, int, str]], list[str]]:
    """Character-level Stata lexer preserving original (line, col) across strings, nested compound quotes,
    nested block comments (`/* ... /* ... */ ... */`), line/star comments, trailing-comment `///`
    continuations, and `#delimit ;` / `cr` directives.
    """
    text = do_text.replace("\r\n", "\n").replace("\r", "\n")
    n = len(text)
    i = 0
    line = 1
    col = 1

    semi_mode = False
    at_stmt_start = True
    only_ws_on_line = True
    stmt_line = 1
    stmt_col = 1
    buf: list[str] = []
    statements: list[tuple[int, int, str]] = []
    lex_unknowns: list[str] = []

    def flush() -> None:
        nonlocal buf, at_stmt_start
        joined = re.sub(r"\s+", " ", "".join(buf)).strip()
        if joined:
            statements.append((stmt_line, stmt_col, joined))
        buf = []
        at_stmt_start = True

    while i < n:
        ch = text[i]

        # 1. `#delimit` directive at statement start
        if at_stmt_start and ch == "#" and text[i : i + 8].lower() == "#delimit" and (
            i + 8 == n or text[i + 8] in (" ", "\t", ";", "\n")
        ):
            line_end = text.find("\n", i)
            if line_end == -1:
                directive_raw = text[i:]
                i = n
            else:
                directive_raw = text[i:line_end]
                i = line_end + 1
                line += 1
                col = 1
                only_ws_on_line = True
            arg = _strip_nested_block_comments_inline(directive_raw[8:])
            slash_pos = arg.find("//")
            if slash_pos != -1:
                arg = arg[:slash_pos]
            arg_clean = arg.strip()
            semi_mode = arg_clean.startswith(";")
            continue

        # 2. Compound double quotes `" ... "' (nestable)
        if ch == "`" and i + 1 < n and text[i + 1] == '"':
            if at_stmt_start:
                stmt_line, stmt_col = line, col
                at_stmt_start = False
            only_ws_on_line = False
            buf.append('"__STR__"')
            i += 2
            col += 2
            depth = 1
            while i < n and depth > 0:
                if text[i] == "`" and i + 1 < n and text[i + 1] == '"':
                    depth += 1
                    i += 2
                    col += 2
                elif text[i] == '"' and i + 1 < n and text[i + 1] == "'":
                    depth -= 1
                    i += 2
                    col += 2
                elif text[i] == "\n":
                    line += 1
                    col = 1
                    i += 1
                else:
                    col += 1
                    i += 1
            if depth > 0 and "UNCLOSED_COMPOUND_QUOTE" not in lex_unknowns:
                lex_unknowns.append("UNCLOSED_COMPOUND_QUOTE")
            continue

        # 3. Standard double quotes "..."
        if ch == '"':
            if at_stmt_start:
                stmt_line, stmt_col = line, col
                at_stmt_start = False
            only_ws_on_line = False
            buf.append('"__STR__"')
            i += 1
            col += 1
            while i < n:
                if text[i] == '"':
                    if i + 1 < n and text[i + 1] == '"':
                        i += 2
                        col += 2
                        continue
                    i += 1
                    col += 1
                    break
                if text[i] == "\n":
                    break
                i += 1
                col += 1
            continue

        # 4. Nestable block comment `/* ... /* ... */ ... */` outside quotes
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            col += 2
            comment_depth = 1
            while i < n and comment_depth > 0:
                if text[i] == "/" and i + 1 < n and text[i + 1] == "*":
                    comment_depth += 1
                    i += 2
                    col += 2
                elif text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    comment_depth -= 1
                    i += 2
                    col += 2
                elif text[i] == "\n":
                    line += 1
                    col = 1
                    only_ws_on_line = True
                    i += 1
                else:
                    col += 1
                    i += 1
            if comment_depth > 0 and "UNCLOSED_BLOCK_COMMENT" not in lex_unknowns:
                lex_unknowns.append("UNCLOSED_BLOCK_COMMENT")
            if not at_stmt_start:
                buf.append(" ")
            continue

        # 5. Star comment `* ...` at statement start
        if at_stmt_start and ch == "*":
            term = ";" if semi_mode else "\n"
            while i < n and text[i] != term:
                if text[i] == "\n":
                    line += 1
                    col = 1
                    only_ws_on_line = True
                else:
                    col += 1
                i += 1
            if semi_mode and i < n and text[i] == ";":
                i += 1
                col += 1
            continue

        # 6. `///` continuation (with optional trailing descriptive note) and `//` line comment
        prev_allows_slash_comment = only_ws_on_line or (i > 0 and text[i - 1] in (" ", "\t", "\n", ";"))
        if ch == "/" and prev_allows_slash_comment:
            if text[i : i + 3] == "///":
                while i < n and text[i] != "\n":
                    i += 1
                    col += 1
                if i < n and text[i] == "\n":
                    i += 1
                    line += 1
                    col = 1
                    only_ws_on_line = True
                if not at_stmt_start:
                    buf.append(" ")
                continue
            if text[i : i + 2] == "//":
                while i < n and text[i] != "\n":
                    i += 1
                    col += 1
                continue

        # 7. Statement delimiters & newlines
        if ch == "\n":
            if not semi_mode:
                flush()
            elif not at_stmt_start:
                buf.append(" ")
            i += 1
            line += 1
            col = 1
            only_ws_on_line = True
            continue

        if semi_mode and ch == ";":
            flush()
            i += 1
            col += 1
            only_ws_on_line = False
            continue

        # 8. Regular token character
        if ch in (" ", "\t"):
            if not at_stmt_start:
                buf.append(" ")
            i += 1
            col += 1
            continue

        if at_stmt_start:
            stmt_line, stmt_col = line, col
            at_stmt_start = False
        only_ws_on_line = False
        buf.append(ch)
        i += 1
        col += 1

    flush()
    return statements, lex_unknowns


def tokenize_stata_statements(do_text: str) -> list[tuple[int, int, str]]:
    statements, _ = tokenize_stata_statements_with_diagnostics(do_text)
    return statements


def normalize_stata_statements(do_text: str) -> list[tuple[int, str]]:
    """Compatibility helper returning `(start_line, masked_statement)` tuples."""
    return [(lno, stmt) for lno, _col, stmt in tokenize_stata_statements(do_text)]


def _strip_prefixes_and_collect_rules(stmt: str) -> tuple[str, list[str], list[str]]:
    cur = stmt.strip()
    prefix_rules: list[str] = []
    prefix_unknowns: list[str] = []
    while cur:
        m = PREFIX_WORD_RE.match(cur)
        if m:
            cur = cur[m.end() :].strip()
            continue
        m = PREFIX_VERSION_COLON_RE.match(cur)
        if m:
            cur = cur[m.end() :].strip()
            continue
        m = PREFIX_BYSORT_COLON_RE.match(cur)
        if m:
            prefix_rules.append("HAS_DESTRUCTIVE_MEMORY_MUTATION")
            cur = cur[m.end() :].strip()
            continue
        m = PREFIX_BY_SORT_OPT_COLON_RE.match(cur)
        if m:
            prefix_rules.append("HAS_DESTRUCTIVE_MEMORY_MUTATION")
            cur = cur[m.end() :].strip()
            continue
        m = PREFIX_BY_READONLY_COLON_RE.match(cur)
        if m:
            cur = cur[m.end() :].strip()
            continue
        m = PREFIX_BY_OTHER_OPT_COLON_RE.match(cur)
        if m:
            prefix_rules.append("HAS_NON_ALLOWLIST_COMMAND")
            prefix_unknowns.append("UNVERIFIED_PREFIX_OPTION_REQUIRES_REVIEW")
            cur = cur[m.end() :].strip()
            continue
        m = PREFIX_FRAME_COLON_RE.match(cur)
        if m:
            prefix_rules.append("HAS_FRAME_OPS")
            cur = cur[m.end() :].strip()
            continue
        m = PREFIX_ESTIMATION_COLON_RE.match(cur)
        if m:
            prefix_rules.append("HAS_ESTIMATES_CHAIN")
            cur = cur[m.end() :].strip()
            continue
        m = PREFIX_GENERIC_COLON_RE.match(cur)
        if m:
            prefix_rules.append("HAS_NON_ALLOWLIST_COMMAND")
            prefix_unknowns.append("UNRECOGNIZED_COLON_PREFIX_REQUIRES_REVIEW")
            cur = cur[m.end() :].strip()
            continue
        break
    return cur, prefix_rules, prefix_unknowns


def _is_verified_readonly_allowlist_command(core: str) -> tuple[bool, str | None]:
    """Check command, subcommand, and options jointly for state/disk side effects.
    Returns `(is_readonly, heavy_rule_if_known_mutation)`.
    """
    if re.search(r"\b_request\s*\(", core, re.IGNORECASE):
        return False, "HAS_DESTRUCTIVE_MEMORY_MUTATION"

    main_clause, opt_clause = _split_cmd_and_options(core)
    if not any(rx.match(main_clause) for rx in TIER1_READONLY_MAIN_RES):
        return False, None

    # `notes: ...` or `notes var: ...` adds notes to the dataset in memory
    if re.match(r"^notes\b", main_clause, re.IGNORECASE) and ":" in main_clause:
        return False, "HAS_DESTRUCTIVE_MEMORY_MUTATION"

    if opt_clause:
        if OPTION_DISK_WRITE_RE.search(opt_clause):
            return False, "HAS_DISK_WRITE_OR_EXPORT"
        if re.match(r"^checksum\b", main_clause, re.IGNORECASE) and re.search(r"\bsave\b", opt_clause, re.IGNORECASE):
            return False, "HAS_DISK_WRITE_OR_EXPORT"
        if OPTION_MEMORY_MUTATION_RE.search(opt_clause):
            return False, "HAS_DESTRUCTIVE_MEMORY_MUTATION"
        if not re.match(r"^(?:use|sysuse)\b", main_clause, re.IGNORECASE) and re.search(r"\bclear\b", opt_clause, re.IGNORECASE):
            return False, "HAS_LOG_OR_SESSION_RESET"
        if re.match(r"^datasig", main_clause, re.IGNORECASE) and not re.fullmatch(r"strict", opt_clause.strip(), re.IGNORECASE):
            return False, None

    return True, None


def analyze_do_text(do_text: str) -> dict[str, Any]:
    tokens, lex_unknowns = tokenize_stata_statements_with_diagnostics(do_text)
    t3_rule_lines: dict[str, list[int]] = {}
    t2_rule_lines: dict[str, list[int]] = {}
    unknowns: list[str] = list(lex_unknowns)

    def add_hit(bucket: dict[str, list[int]], rule: str, lno: int) -> None:
        lines = bucket.setdefault(rule, [])
        if lno not in lines:
            lines.append(lno)

    if lex_unknowns:
        add_hit(t2_rule_lines, "HAS_NON_ALLOWLIST_COMMAND", 1)

    active_count = 0
    for lno, _col, raw_stmt in tokens:
        core, prefix_rules, prefix_unknowns = _strip_prefixes_and_collect_rules(raw_stmt)
        for pr in prefix_rules:
            add_hit(t2_rule_lines, pr, lno)
        for pu in prefix_unknowns:
            if pu not in unknowns:
                unknowns.append(pu)
        if not core:
            continue
        active_count += 1

        # 1. Tier-3 checks (sortseed & integer maxvar >= 3000)
        if SET_SORTSEED_RE.match(core):
            add_hit(t3_rule_lines, "HAS_SORTSEED_REPLAY", lno)
            continue
        m_maxvar = SET_MAXVAR_RE.match(core)
        if m_maxvar:
            if int(m_maxvar.group(1)) >= 3000:
                add_hit(t3_rule_lines, "HAS_MAXVAR_WIDE_BATCH", lno)
            else:
                add_hit(t2_rule_lines, "HAS_LOG_OR_SESSION_RESET", lno)
            continue

        # 2. Tier-2 dynamic / nested execution (requires human/agent review)
        if DYNAMIC_EXEC_RE.match(core):
            add_hit(t2_rule_lines, "HAS_DYNAMIC_OR_NESTED_EXECUTION", lno)
            if "UNRESOLVED_NESTED_DO_MATA_PYTHON_OR_SHELL" not in unknowns:
                unknowns.append("UNRESOLVED_NESTED_DO_MATA_PYTHON_OR_SHELL")
            continue

        # 3. Tier-2 explicit heavy / write / session-mutating / modeling patterns
        matched_heavy = False
        if GRAPH_EXPORT_RE.match(core) or GRAPH_CMD_RE.match(core):
            add_hit(t2_rule_lines, "HAS_GRAPH_EXPORT", lno)
            matched_heavy = True
        if PUTDOCX_RE.match(core):
            add_hit(t2_rule_lines, "HAS_PUTDOCX_OR_PUTEXCEL", lno)
            matched_heavy = True
        if DISK_WRITE_RE.match(core):
            add_hit(t2_rule_lines, "HAS_DISK_WRITE_OR_EXPORT", lno)
            matched_heavy = True
        if LOG_OR_SESSION_RE.match(core):
            add_hit(t2_rule_lines, "HAS_LOG_OR_SESSION_RESET", lno)
            matched_heavy = True
        if FRAME_OPS_RE.search(core):
            add_hit(t2_rule_lines, "HAS_FRAME_OPS", lno)
            matched_heavy = True
        if ESTIMATES_OR_MODEL_RE.match(core):
            add_hit(t2_rule_lines, "HAS_ESTIMATES_CHAIN", lno)
            matched_heavy = True
        if MEMORY_MUTATION_RE.match(core):
            add_hit(t2_rule_lines, "HAS_DESTRUCTIVE_MEMORY_MUTATION", lno)
            matched_heavy = True
        if matched_heavy:
            continue

        # 4. Joint command + subcommand + option read-only allowlist check
        is_ro, mut_rule = _is_verified_readonly_allowlist_command(core)
        if is_ro:
            continue
        if mut_rule is not None:
            add_hit(t2_rule_lines, mut_rule, lno)
            continue

        # 5. Unrecognized / unverified command or subcommand/option form -> conservative Tier-2 + REVIEW_REQUIRED
        add_hit(t2_rule_lines, "HAS_NON_ALLOWLIST_COMMAND", lno)
        if "UNRECOGNIZED_COMMAND_REQUIRES_REVIEW" not in unknowns:
            unknowns.append("UNRECOGNIZED_COMMAND_REQUIRES_REVIEW")

    t3_reasons = [{"rule": r, "lines": lines} for r, lines in t3_rule_lines.items()]
    t2_reasons = [{"rule": r, "lines": lines} for r, lines in t2_rule_lines.items()]

    return {
        "total_lines": len(do_text.splitlines()),
        "active_command_lines": active_count,
        "tier2_triggers": list(t2_rule_lines.keys()),
        "tier3_triggers": list(t3_rule_lines.keys()),
        "reasons_with_lines": t3_reasons + t2_reasons,
        "unknowns": unknowns,
    }


def _intent_matches_keyword(intent_lc: str, kw: str) -> bool:
    """Match ASCII tokens on word boundaries (so 'delta' does not match 'lta') while allowing plural s/es on >=4-char nouns."""
    if kw.isascii() and kw.replace("-", "").isalnum() and " " not in kw:
        suffix = r"(?:s|es)?" if len(kw) >= 4 else ""
        return bool(re.search(rf"(?<![a-z0-9_]){re.escape(kw)}{suffix}(?![a-z0-9_])", intent_lc))
    return kw in intent_lc


def _read_compatibility_contract() -> dict[str, Any]:
    here = Path(__file__).resolve().parent
    for cand in (here.parent / "runtime-compatibility.json", here.parent.parent.parent / "runtime-compatibility.json"):
        try:
            if cand.is_file():
                rec = json.loads(cand.read_bytes())
                rt = rec.get("runtime") or {}
                return {
                    "skill_version": rec.get("skillVersion"),
                    "runtime_version": rt.get("version"),
                    "compatibility_status": rec.get("compatibilityStatus"),
                    "target_heavy_version": "0.2.2",
                }
        except (OSError, ValueError, TypeError):
            continue
    return {
        "skill_version": None,
        "runtime_version": None,
        "compatibility_status": "unknown",
        "target_heavy_version": "0.2.2",
    }


def detect_host_capabilities(mhjung_bin: str | None = None, stata_workbench_home: Path | None = None) -> dict[str, Any]:
    """Read-only probe of local mhjung binary and Stata-Workbench session registry (redacts private paths)."""
    candidates: list[Path] = []
    if mhjung_bin:
        candidates.append(Path(mhjung_bin))
    env_mh = os.environ.get("MHJUNG_STATA_MCP_BIN")
    if env_mh:
        candidates.append(Path(env_mh))
    for bin_name in ("stata-mcp-server", "stata-mcp"):
        which_mh = shutil.which(bin_name)
        if which_mh:
            candidates.append(Path(which_mh))
    candidates.extend([
        Path.home() / ".stata_mcp" / "bin" / "stata-mcp-server",
        Path.home() / ".stata_mcp" / "bin" / "stata-mcp",
        Path.home() / ".local" / "bin" / "stata-mcp-server",
        Path.home() / ".local" / "bin" / "stata-mcp",
        Path("/opt/homebrew/bin/stata-mcp-server"),
        Path("/opt/homebrew/bin/stata-mcp"),
        Path("/usr/local/bin/stata-mcp-server"),
        Path("/usr/local/bin/stata-mcp"),
    ])
    mhjung_present = False
    for cand in candidates:
        try:
            if cand.is_file() and (os.access(cand, os.X_OK) or cand.name in ("stata-mcp-server", "stata-mcp.pkg")):
                mhjung_present = True
                break
        except OSError:
            continue

    wb_home = stata_workbench_home or Path(os.environ.get("STATA_WORKBENCH_HOME", str(Path.home() / ".stata-workbench")))
    sessions_dir = wb_home / "sessions"
    session_files = sorted(sessions_dir.glob("*.json")) if sessions_dir.is_dir() else []

    data_vol = Path("/System/Volumes/Data") if Path("/System/Volumes/Data").exists() else Path.home()
    try:
        sv = os.statvfs(data_vol)
        avail_bytes = int(sv.f_bavail * sv.f_frsize)
    except OSError:
        avail_bytes = None

    return {
        "mhjung_binary_present": mhjung_present,
        "workbench_registered_session_files": len(session_files),
        "disk_available_bytes": avail_bytes,
        "disk_above_20gb_floor": (avail_bytes > 20_000_000_000) if avail_bytes is not None else None,
    }


def advise_route(
    intent: str = "",
    do_file: Path | None = None,
    dta_file: Path | None = None,
    expected_log_kib: int | None = None,
    expected_output_bytes: int | None = None,
    expected_duration_ms: int | None = None,
    live_engines_active: int | None = None,
    global_engine_cap: int = HARD_GLOBAL_ENGINE_CAP,
    needs_propose_edit: bool = False,
    needs_stop_rollback: bool = False,
    frozen_batch: bool = False,
    facts_file: Path | None = None,
    mhjung_bin: str | None = None,
    stata_workbench_home: Path | None = None,
) -> dict[str, Any]:
    triggered_rules: list[str] = []
    reasons: list[dict[str, Any]] = []
    unknowns: list[str] = []
    disallowed: dict[str, list[str]] = {}
    invalid_input = False

    facts: dict[str, Any] = {}
    facts_sha: str | None = None
    if facts_file is not None:
        raw_facts = facts_file.read_bytes()
        facts_sha = _sha256_bytes(raw_facts)
        loaded = json.loads(raw_facts.decode("utf-8"))
        if not isinstance(loaded, dict):
            invalid_input = True
            triggered_rules.append("INVALID_FACTS_JSON_NOT_OBJECT")
        else:
            facts = loaded

    # Validate & merge numeric resource / capacity inputs per source without allowing relaxation
    cli_bytes, ok_cb = _validate_int_field(expected_output_bytes, allow_zero=True)
    cli_kib, ok_ck = _validate_int_field(expected_log_kib, allow_zero=True)
    cli_ms, ok_cm = _validate_int_field(expected_duration_ms, allow_zero=True)
    cli_live, ok_cl = _validate_int_field(live_engines_active, allow_zero=True)
    cli_cap, ok_cc = _validate_int_field(global_engine_cap, allow_zero=False)

    f_bytes, ok_fb = _validate_int_field(facts.get("expected_output_bytes"), allow_zero=True)
    f_kib, ok_fk = _validate_int_field(facts.get("expected_log_kib"), allow_zero=True)
    f_ms, ok_fm = _validate_int_field(facts.get("expected_duration_ms"), allow_zero=True)
    f_live, ok_fl = _validate_int_field(facts.get("live_engines_active"), allow_zero=True)
    f_cap, ok_fc = _validate_int_field(facts.get("global_engine_cap"), allow_zero=False)

    if not all((ok_cb, ok_ck, ok_cm, ok_cl, ok_cc, ok_fb, ok_fk, ok_fm, ok_fl, ok_fc)):
        invalid_input = True
        triggered_rules.append("INVALID_NEGATIVE_OR_NON_INTEGER_BUDGET")
        reasons.append({"rule": "INVALID_NEGATIVE_OR_NON_INTEGER_BUDGET", "lines": []})

    cap_candidates = [c for c in (cli_cap, f_cap) if c is not None]
    if any(c > HARD_GLOBAL_ENGINE_CAP for c in cap_candidates):
        invalid_input = True
        triggered_rules.append("GLOBAL_ENGINE_CAP_EXCEEDS_HARD_MAX_2")
        reasons.append({"rule": "GLOBAL_ENGINE_CAP_EXCEEDS_HARD_MAX_2", "lines": []})
    effective_cap = min([HARD_GLOBAL_ENGINE_CAP, *cap_candidates]) if cap_candidates else HARD_GLOBAL_ENGINE_CAP

    live_candidates = [v for v in (cli_live, f_live) if v is not None]
    if len(set(live_candidates)) > 1:
        invalid_input = True
        triggered_rules.append("CONFLICTING_LIVE_ENGINE_COUNTS")
        reasons.append({"rule": "CONFLICTING_LIVE_ENGINE_COUNTS", "lines": []})
    effective_live = max(live_candidates) if live_candidates else None

    byte_candidates: list[int] = []
    if cli_bytes is not None:
        byte_candidates.append(cli_bytes)
    if cli_kib is not None:
        byte_candidates.append(cli_kib * 1024)
    if f_bytes is not None:
        byte_candidates.append(f_bytes)
    if f_kib is not None:
        byte_candidates.append(f_kib * 1024)
    if len(set(byte_candidates)) > 1:
        triggered_rules.append("CONFLICTING_OUTPUT_BYTE_BOUNDS_CONSERVATIVE_MAX")
        reasons.append({"rule": "CONFLICTING_OUTPUT_BYTE_BOUNDS_CONSERVATIVE_MAX", "lines": []})
        unknowns.append("CONFLICTING_OUTPUT_BYTE_BOUNDS")
    effective_output_bytes = max(byte_candidates) if byte_candidates else None

    ms_candidates = [v for v in (cli_ms, f_ms) if v is not None]
    if len(set(ms_candidates)) > 1:
        triggered_rules.append("CONFLICTING_DURATION_BOUNDS_CONSERVATIVE_MAX")
        reasons.append({"rule": "CONFLICTING_DURATION_BOUNDS_CONSERVATIVE_MAX", "lines": []})
        unknowns.append("CONFLICTING_DURATION_BOUNDS")
    effective_duration_ms = max(ms_candidates) if ms_candidates else None

    needs_propose_edit = bool(needs_propose_edit or facts.get("needs_propose_edit", False))
    needs_stop_rollback = bool(needs_stop_rollback or facts.get("needs_stop_rollback", False))
    frozen_batch = bool(frozen_batch or facts.get("frozen_batch", False))

    intent_lc = intent.lower()

    source_sha: str | None = None
    do_info: dict[str, Any] | None = None
    if do_file is not None:
        raw_do = do_file.read_bytes()
        source_sha = _sha256_bytes(raw_do)
        do_info = analyze_do_text(raw_do.decode("utf-8", errors="replace"))
        triggered_rules.extend(do_info["tier3_triggers"])
        triggered_rules.extend(do_info["tier2_triggers"])
        reasons.extend(do_info["reasons_with_lines"])
        unknowns.extend(u for u in do_info["unknowns"] if u not in unknowns)
        if do_info["active_command_lines"] >= 10:
            triggered_rules.append("ACTIVE_COMMANDS_GE_10")
            reasons.append({"rule": "ACTIVE_COMMANDS_GE_10", "lines": []})

    dta_info = inspect_dta_header(dta_file) if dta_file is not None else None
    if dta_file is not None and source_sha is None and dta_file.is_file():
        source_sha = _sha256_file_stream(dta_file)
    if dta_info and dta_info.get("nvar") and int(dta_info["nvar"]) >= 3000:
        triggered_rules.append("WIDE_DTA_NVAR_GE_3000")
        reasons.append({"rule": "WIDE_DTA_NVAR_GE_3000", "lines": []})
    if dta_info and dta_info.get("has_nonempty_strl_hint"):
        triggered_rules.append("DTA_HAS_NONEMPTY_STRL_BLOCK")
        reasons.append({"rule": "DTA_HAS_NONEMPTY_STRL_BLOCK", "lines": []})

    # Boundary-inclusive heavy rules (`>= 262,144` bytes or `>= 30,000` ms -> TIER_2)
    if effective_output_bytes is not None and effective_output_bytes >= TIER1_MAX_OUTPUT_BYTES_EXCLUSIVE:
        triggered_rules.append("EXPECTED_OUTPUT_BYTES_GE_262144")
        reasons.append({"rule": "EXPECTED_OUTPUT_BYTES_GE_262144", "lines": []})
    if effective_duration_ms is not None and effective_duration_ms >= TIER1_MAX_DURATION_MS_EXCLUSIVE:
        triggered_rules.append("EXPECTED_DURATION_MS_GE_30000")
        reasons.append({"rule": "EXPECTED_DURATION_MS_GE_30000", "lines": []})

    if needs_propose_edit:
        triggered_rules.append("NEEDS_PROPOSE_EDIT_DIFF_GATE")
        reasons.append({"rule": "NEEDS_PROPOSE_EDIT_DIFF_GATE", "lines": []})
    if needs_stop_rollback:
        triggered_rules.append("NEEDS_TRANSACTIONAL_STOP_ROLLBACK")
        reasons.append({"rule": "NEEDS_TRANSACTIONAL_STOP_ROLLBACK", "lines": []})
    if frozen_batch:
        triggered_rules.append("FROZEN_UNATTENDED_BATCH")
        reasons.append({"rule": "FROZEN_UNATTENDED_BATCH", "lines": []})

    for kw in TIER3_INTENT_KEYWORDS:
        if _intent_matches_keyword(intent_lc, kw):
            rule = f"INTENT_TIER3:{kw}"
            triggered_rules.append(rule)
            reasons.append({"rule": rule, "lines": []})
            break

    for kw in TIER2_INTENT_KEYWORDS:
        if _intent_matches_keyword(intent_lc, kw):
            rule = f"INTENT_TIER2:{kw}"
            triggered_rules.append(rule)
            reasons.append({"rule": rule, "lines": []})

    tier0_candidate = any(_intent_matches_keyword(intent_lc, kw) for kw in TIER0_ONLY_KEYWORDS) and do_file is None
    has_ext_missing_token = bool(EXTENDED_MISSING_TOKEN_RE.search(intent))
    tier0_escalated = any(_intent_matches_keyword(intent_lc, kw) for kw in TIER0_ESCALATION_KEYWORDS) or has_ext_missing_token
    if dta_info and dta_info.get("has_nonempty_strl_hint"):
        tier0_escalated = True
    if tier0_candidate and tier0_escalated:
        triggered_rules.append("TIER0_DISQUALIFIED_NEEDS_OBSERVATION_OR_LABEL_DECODE")
        disallowed["TIER_0"] = ["HEADERS_DO_NOT_VERIFY_UNIQUE_KEYS_VALUE_LABELS_EXTENDED_MISSING_OR_STRL"]

    caps = detect_host_capabilities(mhjung_bin=mhjung_bin, stata_workbench_home=stata_workbench_home)

    tier3_reasons = [
        r
        for r in triggered_rules
        if r in ("FROZEN_UNATTENDED_BATCH", "HAS_SORTSEED_REPLAY", "HAS_MAXVAR_WIDE_BATCH", "WIDE_DTA_NVAR_GE_3000")
        or r.startswith("INTENT_TIER3:")
    ]

    tier2_rule_set = {
        "HAS_DISK_WRITE_OR_EXPORT",
        "HAS_GRAPH_EXPORT",
        "HAS_PUTDOCX_OR_PUTEXCEL",
        "HAS_LOG_OR_SESSION_RESET",
        "HAS_FRAME_OPS",
        "HAS_ESTIMATES_CHAIN",
        "HAS_DESTRUCTIVE_MEMORY_MUTATION",
        "HAS_DYNAMIC_OR_NESTED_EXECUTION",
        "HAS_NON_ALLOWLIST_COMMAND",
        "ACTIVE_COMMANDS_GE_10",
        "EXPECTED_OUTPUT_BYTES_GE_262144",
        "EXPECTED_DURATION_MS_GE_30000",
        "CONFLICTING_OUTPUT_BYTE_BOUNDS_CONSERVATIVE_MAX",
        "CONFLICTING_DURATION_BOUNDS_CONSERVATIVE_MAX",
        "NEEDS_PROPOSE_EDIT_DIFF_GATE",
        "NEEDS_TRANSACTIONAL_STOP_ROLLBACK",
        "INVALID_NEGATIVE_OR_NON_INTEGER_BUDGET",
    }
    tier2_reasons = [r for r in triggered_rules if r in tier2_rule_set or r.startswith("INTENT_TIER2:")]

    pure_tier0_eligible = (
        not invalid_input
        and tier0_candidate
        and not tier0_escalated
        and not tier2_reasons
        and not any(r for r in tier3_reasons if r != "WIDE_DTA_NVAR_GE_3000")
        and not needs_propose_edit
        and not needs_stop_rollback
    )
    if pure_tier0_eligible:
        tier3_reasons = []
    pure_tier0 = pure_tier0_eligible

    # Check conservative preconditions for entering TIER_1 when not TIER_0 / TIER_3 / TIER_2
    if not pure_tier0 and not tier3_reasons and not tier2_reasons:
        if do_file is None:
            clear_readonly_intent = (
                tier0_escalated
                or has_ext_missing_token
                or any(kw in intent_lc for kw in TIER1_READONLY_INTENT_KEYWORDS)
            )
            if not intent.strip() or not clear_readonly_intent:
                triggered_rules.append("AMBIGUOUS_INTENT_REQUIRES_REVIEW")
                reasons.append({"rule": "AMBIGUOUS_INTENT_REQUIRES_REVIEW", "lines": []})
                unknowns.append("AMBIGUOUS_INTENT_WITHOUT_DO_FILE")
                tier2_reasons.append("AMBIGUOUS_INTENT_REQUIRES_REVIEW")
        if effective_duration_ms is None or effective_output_bytes is None:
            triggered_rules.append("MISSING_CONSERVATIVE_UPPER_BOUNDS_FOR_TIER1")
            reasons.append({"rule": "MISSING_CONSERVATIVE_UPPER_BOUNDS_FOR_TIER1", "lines": []})
            tier2_reasons.append("MISSING_CONSERVATIVE_UPPER_BOUNDS_FOR_TIER1")

    compat = _read_compatibility_contract()
    wb_engine = (
        f"stata-workbench-v{compat['runtime_version']}"
        if compat.get("runtime_version") and compat.get("compatibility_status") == "pinned"
        else "stata-workbench-shared-session"
    )

    if tier3_reasons:
        rec_tier = "TIER_3"
        engine = "stata-mp-batch-or-r-mplus-pipeline"
        fallback = wb_engine
        disallowed["TIER_1"] = ["UNATTENDED_BATCH_OR_ISOLATED_SORTSEED_OR_WIDE_MAXVAR_OR_MPLUS_REQUIRED"]
    elif tier2_reasons or invalid_input:
        rec_tier = "TIER_2"
        engine = wb_engine
        fallback = "stata-mp-batch"
        t1_blocks: list[str] = []
        if "HAS_GRAPH_EXPORT" in tier2_reasons or "HAS_PUTDOCX_OR_PUTEXCEL" in tier2_reasons:
            t1_blocks.append("MACOS_GUI_PNG_R1_AND_PUTDOCX_HYGIENE")
        if "HAS_LOG_OR_SESSION_RESET" in tier2_reasons or "EXPECTED_OUTPUT_BYTES_GE_262144" in tier2_reasons:
            t1_blocks.append("LOG_CLOSE_TAIL_DROP_OR_256KIB_LIGHT_CEILING")
        if "EXPECTED_DURATION_MS_GE_30000" in tier2_reasons:
            t1_blocks.append("DURATION_GE_30S_REQUIRES_STOP_ROLLBACK_CAPABILITY")
        if "HAS_ESTIMATES_CHAIN" in tier2_reasons:
            t1_blocks.append("LLM_PUSH_CLEARS_ERETURN_RISK")
        if (
            "HAS_FRAME_OPS" in tier2_reasons
            or "HAS_DESTRUCTIVE_MEMORY_MUTATION" in tier2_reasons
            or "NEEDS_TRANSACTIONAL_STOP_ROLLBACK" in tier2_reasons
        ):
            t1_blocks.append("NO_110_OF_110_STOP_STATE_ROLLBACK")
        if "HAS_DISK_WRITE_OR_EXPORT" in tier2_reasons:
            t1_blocks.append("TIER1_READ_ONLY_POLICY")
        if "NEEDS_PROPOSE_EDIT_DIFF_GATE" in tier2_reasons:
            t1_blocks.append("NO_VSCODE_WRITE_ONLY_DIFF_GATE")
        if "MISSING_CONSERVATIVE_UPPER_BOUNDS_FOR_TIER1" in tier2_reasons:
            t1_blocks.append("UNKNOWN_DURATION_OR_BYTE_UPPER_BOUND")
        if "HAS_NON_ALLOWLIST_COMMAND" in tier2_reasons or "AMBIGUOUS_INTENT_REQUIRES_REVIEW" in tier2_reasons:
            t1_blocks.append("NON_ALLOWLIST_COMMAND_OR_AMBIGUOUS_INTENT")
        disallowed["TIER_1"] = t1_blocks or ["HEAVY_OR_CONSERVATIVE_WORKFLOW_REQUIRES_WORKBENCH"]
    elif pure_tier0:
        rec_tier = "TIER_0"
        engine = "python-stdlib-dta-binary-check"
        fallback = wb_engine
    else:
        if caps["mhjung_binary_present"]:
            rec_tier = "TIER_1"
            engine = "mhjung0822-stata-mcp-0.15.0"
            fallback = wb_engine
        else:
            rec_tier = "TIER_2"
            engine = wb_engine
            fallback = "stata-mp-batch"
            triggered_rules.append("MHJUNG_BINARY_ABSENT_FALLBACK_TO_TIER2")
            reasons.append({"rule": "MHJUNG_BINARY_ABSENT_FALLBACK_TO_TIER2", "lines": []})

    preflight_checks = ["PROTECT_FROZEN_DATA_READ_ONLY"]
    if rec_tier in ("TIER_1", "TIER_2", "TIER_3"):
        preflight_checks.append("GLOBAL_LIVE_STATA_ENGINES_LE_2")
    if rec_tier == "TIER_1":
        preflight_checks.extend([
            "ISOLATED_HOME_PLUS_PERSONAL_SCRATCH_ROOT",
            "ENFORCE_6_MHJUNG_LIGHT_GUARDRAILS",
            "SINGLE_REQUEST_LT_30000MS_AND_LT_262144B",
        ])
    elif rec_tier == "TIER_2":
        preflight_checks.extend([
            "DISK_STATVFS_GT_20GB_FOR_CHECKPOINT_AND_WRITES",
            "EXPLICIT_SESSION_ID_BINDING",
        ])
    elif rec_tier == "TIER_3":
        preflight_checks.extend([
            "SET_LINESIZE_255_BEFORE_DATASIGNATURE",
            "VERIFY_WINDOWS_GRANT_IF_CROSS_DEVICE_MPLUS",
        ])

    write_blocked_low_disk = (
        caps["disk_above_20gb_floor"] is False
        and ("HAS_DISK_WRITE_OR_EXPORT" in triggered_rules or rec_tier in ("TIER_2", "TIER_3"))
    )
    capacity_blocked = (
        effective_live is not None
        and rec_tier in ("TIER_1", "TIER_2", "TIER_3")
        and any(v >= effective_cap for v in live_candidates)
    )
    if capacity_blocked:
        triggered_rules.append("GLOBAL_ENGINE_CAP_REACHED_NO_DISPATCH")
        reasons.append({"rule": "GLOBAL_ENGINE_CAP_REACHED_NO_DISPATCH", "lines": []})

    if capacity_blocked or write_blocked_low_disk or invalid_input:
        decision = "BLOCKED_NO_DISPATCH"
    elif unknowns:
        decision = "REVIEW_REQUIRED"
    else:
        decision = "ALLOW_RECOMMENDED_ROUTE"

    ruleset_sha = _sha256_bytes(Path(__file__).read_bytes()) if Path(__file__).is_file() else None

    return {
        "schema": RULESET_VERSION,
        "ruleset_sha256": ruleset_sha,
        "source_sha256": source_sha,
        "facts_sha256": facts_sha,
        "recommended_tier": rec_tier,
        "decision": decision,
        "dispatch": False,
        "invalid_input": invalid_input,
        "engine": engine,
        "fallback_engine": fallback,
        "compatibility_contract": compat,
        "effective_bounds": {
            "expected_duration_ms": effective_duration_ms,
            "expected_output_bytes": effective_output_bytes,
            "live_engines_active": effective_live,
            "global_engine_cap": effective_cap,
        },
        "triggered_rules": sorted(set(triggered_rules)),
        "reasons": reasons,
        "unknowns": unknowns,
        "disallowed_tiers": disallowed,
        "preflight_checks": preflight_checks,
        "write_blocked_low_disk": write_blocked_low_disk,
        "capacity_blocked": capacity_blocked,
        "do_analysis": do_info,
        "dta_header": dta_info,
        "host_capabilities": caps,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--intent", default="", help="Natural-language summary of the Stata/.dta step")
    parser.add_argument("--do-file", type=Path, help="Optional path to a .do file to scan statically (0 engines)")
    parser.add_argument("--dta-file", type=Path, help="Optional path to a .dta file for binary header inspection")
    parser.add_argument("--facts-json", type=Path, help="Optional JSON file with step bounds (duration, bytes, live_engines_active)")
    parser.add_argument("--expected-log-kib", type=int, default=None, help="Estimated output size in KiB (<256 for Tier 1)")
    parser.add_argument("--expected-output-bytes", type=int, default=None, help="Estimated output size in UTF-8 bytes (<262144 for Tier 1)")
    parser.add_argument("--expected-duration-ms", type=int, default=None, help="Estimated runtime in milliseconds (<30000 for Tier 1)")
    parser.add_argument("--live-engines-active", type=int, default=None, help="Currently active Stata engines across hosts (cap 2)")
    parser.add_argument("--needs-propose-edit", action="store_true", help="Requires VS Code write-only Diff approval")
    parser.add_argument("--needs-stop-rollback", action="store_true", help="Requires 110/110 transactional Stop rollback")
    parser.add_argument("--frozen-batch", action="store_true", help="Frozen single-entry unattended batch replay")
    parser.add_argument("--mhjung-bin", help="Optional explicit path to mhjung stata-mcp binary for capability check")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    advice = advise_route(
        intent=args.intent,
        do_file=args.do_file,
        dta_file=args.dta_file,
        facts_file=args.facts_json,
        expected_log_kib=args.expected_log_kib,
        expected_output_bytes=args.expected_output_bytes,
        expected_duration_ms=args.expected_duration_ms,
        live_engines_active=args.live_engines_active,
        needs_propose_edit=args.needs_propose_edit,
        needs_stop_rollback=args.needs_stop_rollback,
        frozen_batch=args.frozen_batch,
        mhjung_bin=args.mhjung_bin,
    )
    print(json.dumps(advice, ensure_ascii=False, indent=2))
    if advice["capacity_blocked"] or advice["write_blocked_low_disk"]:
        return 4
    if advice["invalid_input"]:
        return 2
    if advice["decision"] == "REVIEW_REQUIRED":
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
