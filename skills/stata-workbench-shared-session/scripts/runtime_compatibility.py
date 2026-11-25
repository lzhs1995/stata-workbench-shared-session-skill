"""Validate the current skill record; no runtime, host or network is accessed."""
import argparse
import json
from pathlib import Path
import re

SCHEMA = "stata-workbench-skill-compatibility/3"
EXTENSION_ID = "lzhs1995.stata-workbench-shared-session"
RUNTIME_VERSION = "0.2.1"
COMMANDS = {"sessions", "status", "run", "stop", "propose-edit", "reconcile", "continue"}
PIN_FIELDS = ("tag", "commit", "bundleSha256", "vsixSha256")


def report(record):
    problems = []
    runtime = record.get("runtime") or {}
    route = record.get("agentRoute") or {}
    acceptance = record.get("acceptance") or {}
    if record.get("schema") != SCHEMA:
        problems.append("UNSUPPORTED_COMPATIBILITY_SCHEMA")
    if not re.fullmatch(r"0\.1\.0-dev\.[1-9][0-9]*", str(record.get("skillVersion", ""))):
        problems.append("INVALID_SKILL_VERSION")
    if runtime.get("extensionId") != EXTENSION_ID or runtime.get("version") != RUNTIME_VERSION:
        problems.append("WRONG_RUNTIME_IDENTITY")
    if runtime.get("repository") != "https://github.com/lzhs1995/stata-workbench-shared-session":
        problems.append("WRONG_RUNTIME_REPOSITORY")
    if route.get("path") != "tools/workbench_agent.py" or set(route.get("commands") or []) != COMMANDS:
        problems.append("WRONG_AGENT_ROUTE")
    if route.get("maxSessions") != 2:
        problems.append("WRONG_SESSION_LIMIT")
    if route.get("stateRoot") != "~/.stata-workbench" or route.get("stateRootEnvironment") != "STATA_WORKBENCH_HOME":
        problems.append("WRONG_STATE_ROOT")
    pending = ["runtime." + name for name in PIN_FIELDS if runtime.get(name) is None]
    for name, length in (("commit", 40), ("bundleSha256", 64), ("vsixSha256", 64)):
        value = runtime.get(name)
        if value is not None and (not isinstance(value, str) or not re.fullmatch("[0-9a-f]{%d}" % length, value) or value == "0" * length):
            problems.append("INVALID_PIN:runtime." + name)
    if runtime.get("tag") is not None and runtime["tag"] != "v" + runtime.get("version", ""):
        problems.append("INVALID_PIN:runtime.tag")
    status = record.get("compatibilityStatus")
    if status not in ("pending", "pinned"):
        problems.append("INVALID_COMPATIBILITY_STATUS")
    if status == "pinned":
        if pending:
            problems.append("PINNED_WITH_MISSING_FIELDS")
        if acceptance.get("status") != "reviewed" or not isinstance(acceptance.get("evidence"), str) or not acceptance["evidence"].strip():
            problems.append("ACCEPTANCE_REVIEW_MISSING")
    allowed = status == "pinned" and not pending and not problems
    return {"manifestValid": not problems, "compatibilityStatus": status,
            "installationAllowed": allowed, "pinsComplete": not pending,
            "pinsVerified": False, "pendingFields": pending, "problems": problems,
            "note": "Structure only; exact runtime/VSIX comparison and live acceptance are separate."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    result = report(json.loads(args.manifest.read_bytes()))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["installationAllowed"] else 2)
