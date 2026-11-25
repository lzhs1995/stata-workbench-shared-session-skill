"""Check current guide examples separately from exact runtime compatibility.

Inputs: this skill repository and a checkout of the runtime at the tag named in
runtime-compatibility.json. Read-only; prints JSON. Full mode exits 0 for PASS,
2 for FAIL. --guide-only exits 0 for GUIDE_ONLY_PASS with pinsVerified=false.
Daily full mode requires complete reviewed pins, a git checkout and a VSIX;
legacy fixture checks retain their explicitly reported notChecked fields.

Rules
- Every `--option` inside a fenced code block or an inline code span in the
  skill's Markdown must be an argparse option of the runtime's tools/*.py or of
  this repository's scripts/*.py, or be listed in scripts/known_external_flags.json.
  When the same line or span names a script (`shared_stata.py`), the option must
  belong to that script.
  Entries marked "historical" may appear only in inline code (they document
  options that do not exist), never in a fenced command block.
- Every `stata-workbench.<id>` must be a command contributed by package.json.
- runtime-compatibility.json pins must equal the checkout (version, bundle sha256,
  client constants). `runtime.commit` is compared with the checkout's HEAD when the
  runtime root is a git checkout; `runtime.vsixSha256` is compared only with a VSIX
  passed by --vsix. A pin that could not be compared is listed in "notChecked", so
  a source archive without .git never counts as commit-verified.
- Scanned Markdown: skills/**/*.md, README*.md and AGENTS*.md at the repository root.
  Historical archive/ material is not current daily operating guidance.
- Zero checked options or zero checked commands is a FAIL (vacuous gate).
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import shlex
from types import SimpleNamespace
import importlib.util

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("runtime_compatibility", Path(__file__).with_name("runtime_compatibility.py"))
_compatibility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_compatibility)
FLAG = re.compile(r"(?:(?<=^)|(?<=[\s`'\"(\[|=]))(--[a-z][a-z0-9]*(?:-[a-z0-9]+)*)")
SCRIPT = re.compile(r"([A-Za-z0-9_]+\.py)\b")
COMMAND = re.compile(r"\bstata-workbench\.([A-Za-z][A-Za-z0-9]*)\b")
FENCE = re.compile(r"^\s*(```|~~~)")
INLINE = re.compile(r"`([^`\n]+)`")


def argparse_options(paths):
    """Map script file name -> set of its `--options` (argparse add_argument literals)."""
    found = {}
    for path in paths:
        tree = ast.parse(Path(path).read_text(encoding="utf-8"), filename=str(path))
        options = found.setdefault(Path(path).name, set())
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "add_argument":
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and arg.value.startswith("--"):
                        options.add(arg.value)
    return found


def markdown_mentions(files):
    """Yield (file, line, kind, text) for fenced code lines and inline code spans."""
    for path in files:
        fenced = False
        for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
            if FENCE.match(line):
                fenced = not fenced
                continue
            if fenced:
                yield path, number, "fenced", line
            else:
                for span in INLINE.findall(line):
                    yield path, number, "inline", span


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def module_constants(path, names):
    values = {}
    for node in ast.parse(Path(path).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in names:
                    values[target.id] = node.value.value
    return values


def git_head(root):
    if not (Path(root) / ".git").exists():
        return None
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def daily_examples(files, agent_path):
    """Execute only argparse construction, never import/call the runtime client."""
    tree = ast.parse(agent_path.read_text(encoding="utf-8"))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    setup = []
    for node in main.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "args" for t in node.targets):
            break
        setup.append(node)
    else:
        raise ValueError("missing parser boundary; refusing to execute runtime main")
    # This boundary intentionally accepts only the documented parser builder.
    allowed_calls = {"ArgumentParser", "add_argument", "add_subparsers", "add_parser"}
    for node in ast.walk(ast.Module(body=setup, type_ignores=[])):
        if isinstance(node, ast.Call) and (not isinstance(node.func, ast.Attribute) or node.func.attr not in allowed_calls):
            raise ValueError("unexpected executable parser setup")
    env = {"argparse": argparse, "Path": Path, "shared": SimpleNamespace(agent_name=str), "__doc__": "offline parser check"}
    exec(compile(ast.Module(body=setup, type_ignores=[]), str(agent_path), "exec"), env)
    parser, problems, seen, count = env["parser"], [], set(), 0
    for path, line, kind, text in markdown_mentions(files):
        if kind != "fenced" or not re.match(r"\s*(?:python3\s|&\s+\$WbPython\s)", text):
            continue
        words = shlex.split(text)
        positions = [i for i, word in enumerate(words) if word in ("$WB_AGENT", "$WbAgent")]
        if not positions:
            continue
        count += 1
        try:
            args = parser.parse_args(words[positions[0]+1:])
            if args.command not in _compatibility.COMMANDS:
                raise ValueError("private or unknown command")
            if args.command == "status" and not (args.session or args.workflow):
                raise ValueError("status requires explicit session or original workflow")
            seen.add(args.command)
        except (SystemExit, ValueError) as error:
            problems.append({"where": f"{path}:{line}", "problem": "INVALID_DAILY_EXAMPLE", "detail": str(error)})
    if seen != _compatibility.COMMANDS:
        problems.append({"problem": "DAILY_COMMAND_COVERAGE_MISSING", "missing": sorted(_compatibility.COMMANDS-seen)})
    return {"examplesChecked": count, "commands": sorted(seen), "problems": problems}


def check(skill_root, runtime_root, vsix=None, guide_only=False):
    skill_root, runtime_root = Path(skill_root).resolve(), Path(runtime_root).resolve()
    compat = json.loads((skill_root / "runtime-compatibility.json").read_bytes())
    allow = json.loads((skill_root / "scripts/known_external_flags.json").read_bytes())["options"]
    by_script = argparse_options(sorted((runtime_root / "tools").glob("*.py")))
    by_script.update(argparse_options(sorted((skill_root / "scripts").glob("*.py"))))
    known = set().union(*by_script.values()) if by_script else set()
    runtime_options = set().union(*argparse_options(sorted((runtime_root / "tools").glob("*.py"))).values())
    package = json.loads((runtime_root / "package.json").read_bytes())
    commands = {c["command"] for c in package.get("contributes", {}).get("commands", [])}
    files = sorted((skill_root / "skills").rglob("*.md")) + sorted(skill_root.glob("README*.md"))
    files += sorted(skill_root.glob("AGENTS*.md"))
    problems, used_allow = [], set()
    flags_checked = commands_checked = 0
    for path, line, kind, text in markdown_mentions(files):
        where = f"{path.relative_to(skill_root)}:{line}"
        named = [name for name in SCRIPT.findall(text) if name in by_script]
        for option in FLAG.findall(text):
            flags_checked += 1
            entry = allow.get(option)
            if entry is not None:
                used_allow.add(option)
                if entry.get("category") == "historical" and kind == "fenced":
                    problems.append({"where": where, "problem": "HISTORICAL_OPTION_IN_COMMAND_BLOCK", "option": option})
                continue
            if named:
                if not any(option in by_script[name] for name in named):
                    problems.append({"where": where, "problem": "OPTION_NOT_IN_NAMED_SCRIPT",
                                     "option": option, "scripts": named})
            elif option not in known:
                problems.append({"where": where, "problem": "UNKNOWN_OPTION", "option": option})
    for path in files:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for name in COMMAND.findall(line):
                commands_checked += 1
                if "stata-workbench." + name not in commands:
                    problems.append({"where": f"{path.relative_to(skill_root)}:{number}",
                                     "problem": "UNKNOWN_COMMAND", "command": "stata-workbench." + name})
    runtime = compat.get("runtime") or {}
    daily = compat.get("schema") == _compatibility.SCHEMA
    guide = None
    validation = None
    if daily:
        validation = _compatibility.report(compat)
        problems += [{"problem": "INVALID_COMPATIBILITY", "detail": p} for p in validation["problems"]]
        guide = daily_examples(files, runtime_root / "tools/workbench_agent.py")
        problems += guide["problems"]
        if package.get("publisher", "") + "." + package.get("name", "") != runtime.get("extensionId") or package.get("version") != _compatibility.RUNTIME_VERSION:
            problems.append({"problem": "DAILY_RUNTIME_IDENTITY_MISMATCH"})
    if guide_only:
        if not daily:
            problems.append({"problem": "GUIDE_ONLY_REQUIRES_DAILY_SCHEMA"})
        if not flags_checked or not commands_checked:
            problems.append({"problem": "VACUOUS_SKILL"})
        return {"verdict": "GUIDE_ONLY_PASS" if not problems else "FAIL", "pinsVerified": False,
                "compatibility": validation, "guide": guide, "optionsChecked": flags_checked,
                "commandsChecked": commands_checked, "markdownFiles": [str(p.relative_to(skill_root)) for p in files],
                "problems": problems}
    client = module_constants(runtime_root / "tools/verified_workbench.py", {"VERSION", "BUNDLE_SHA256"})
    bundle = sha256(runtime_root / "dist/extension.js")
    pins = {
        "versionMatchesPackage": runtime.get("version") == package.get("version"),
        "tagMatchesVersion": runtime.get("tag") == "v" + str(package.get("version")),
        "bundleSha256MatchesCheckout": runtime.get("bundleSha256") == bundle,
        "clientPinsMatch": client.get("VERSION") == package.get("version") and client.get("BUNDLE_SHA256") == bundle,
    }
    not_checked = []
    head = git_head(runtime_root)
    if head is None:
        not_checked.append("runtime.commit")
    else:
        pins["commitMatchesCheckout"] = runtime.get("commit") == head
    if vsix is None:
        not_checked.append("runtime.vsixSha256")
    else:
        pins["vsixSha256MatchesFile"] = runtime.get("vsixSha256") == sha256(vsix)
    if daily:
        if not validation["installationAllowed"]:
            problems.append({"problem": "COMPATIBILITY_PENDING_OR_INVALID"})
        if not_checked:
            problems.append({"problem": "EXACT_PINS_NOT_CHECKED", "fields": list(not_checked)})
        if head is not None and runtime.get("tag"):
            tag = subprocess.run(["git", "-C", str(runtime_root), "rev-parse", runtime["tag"]+"^{commit}"], capture_output=True, text=True)
            pins["tagCommitMatches"] = tag.returncode == 0 and tag.stdout.strip() == head
    problems += [{"problem": "PIN_MISMATCH", "check": k} for k, ok in pins.items() if not ok]
    if not runtime_options or not commands:
        problems.append({"problem": "VACUOUS_RUNTIME", "runtimeOptions": len(runtime_options), "commands": len(commands)})
    if flags_checked == 0 or commands_checked == 0:
        problems.append({"problem": "VACUOUS_SKILL", "optionsChecked": flags_checked, "commandsChecked": commands_checked})
    return {"verdict": "PASS" if not problems else "FAIL", "runtimeRoot": str(runtime_root),
            "pinsVerified": not problems and not not_checked, "guide": guide, "compatibility": validation,
            "optionsChecked": flags_checked, "commandsChecked": commands_checked,
            "runtimeOptions": len(runtime_options), "runtimeCommands": len(commands), "pins": pins,
            "notChecked": not_checked, "markdownFiles": [str(p.relative_to(skill_root)) for p in files],
            "unusedAllowEntries": sorted(set(allow) - used_allow), "problems": problems}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runtime-root", type=Path, required=True,
                        help="checkout of lzhs1995/stata-workbench-shared-session at the pinned tag")
    parser.add_argument("--skill-root", type=Path, default=ROOT)
    parser.add_argument("--vsix", type=Path, help="released VSIX to compare with runtime.vsixSha256")
    parser.add_argument("--guide-only", action="store_true", help="check current daily parser examples; never certify final pins")
    args = parser.parse_args()
    out = check(args.skill_root, args.runtime_root, args.vsix, args.guide_only)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    sys.exit(0 if out["verdict"] in ("PASS", "GUIDE_ONLY_PASS") else 2)
