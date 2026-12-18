"""Install skill routes with recoverable exact-target backups; default dry-run."""
import argparse
import datetime
import json
from pathlib import Path
import shutil
import os
import importlib.util

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("runtime_compatibility", Path(__file__).with_name("runtime_compatibility.py"))
_compatibility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_compatibility)


def journal(path, value):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as handle:
        json.dump(value, handle, indent=2)
        handle.flush()
        os.fsync(handle.fileno())


def is_route_link(path):
    return path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction())


def link_route(target, referent):
    try:
        target.symlink_to(referent, target_is_directory=True)
    except OSError as error:
        if os.name == "nt" and getattr(error, "winerror", None) == 1314:
            import _winapi
            _winapi.CreateJunction(str(referent), str(target))
            return
        raise


def same_route_target(target, expected):
    if not is_route_link(target):
        return False
    raw = os.readlink(target)
    if os.name == "nt" and raw.startswith("\\\\?\\"):
        raw = raw[4:]
    return Path(raw) == expected


def unlink_route(target):
    if os.name == "nt" and hasattr(target, "is_junction") and target.is_junction() and not target.is_symlink():
        os.rmdir(target)
    else:
        target.unlink()


def install(prefix, user_root, apply=False):
    record = json.loads((ROOT / "runtime-compatibility.json").read_bytes())
    validation = _compatibility.report(record)
    if not validation["manifestValid"]:
        raise ValueError("INVALID_COMPATIBILITY: " + json.dumps(validation))
    version = record["skillVersion"]
    dest = Path(prefix).resolve() / version
    source = ROOT / "skills/stata-workbench-shared-session"
    routes = [Path(user_root) / client / "skills/stata-workbench-shared-session" for client in (".claude", ".agents", ".codex")]
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    # Backups live under the prefix, never next to the route: a sibling directory
    # inside a skills folder still holds a SKILL.md with the same name, so a client
    # scanning skills/*/SKILL.md would see several versions of this skill.
    backups = Path(prefix).resolve() / "route-backups" / stamp
    plan = {"version": version, "destination": str(dest), "apply": apply,
            "routes": [{"path": str(p), "backup": str(backups / p.parts[-3] / p.name)} for p in routes],
            "runtimeTouched": False,
            "runtime": record["runtime"]["tag"], "compatibility": validation}
    if not apply:
        return plan
    if not validation["installationAllowed"]:
        raise ValueError("COMPATIBILITY_PENDING: supervisor must pin the exact build before installation")
    if dest.exists():
        raise FileExistsError("version already installed; never overwrite it: " + str(dest))
    # Copy only tracked skill/runtime contract, not receipts or arbitrary scratch.
    dest.mkdir(parents=True, exist_ok=False)
    # The export may carry a discovery sidecar. Generate this one file from
    # the validated record below; copying it would conflict with exclusive creation.
    shutil.copytree(source, dest / "skills/stata-workbench-shared-session",
                    ignore=lambda directory, names: {"runtime-compatibility.json"}
                    if Path(directory) == source else set())
    # Current route carries its validator, not historical receipt checkers.
    checks = dest / "skills/stata-workbench-shared-session/scripts"
    checks.mkdir(exist_ok=True)
    for name in ("runtime_compatibility.py", "stata_route_advisor.py"):
        shutil.copy2(ROOT / "scripts" / name, checks / name)
    # Both copies are the exact validated in-memory record, not a later reread.
    for target in (dest / "runtime-compatibility.json", dest / "skills/stata-workbench-shared-session/runtime-compatibility.json"):
        journal(target, record)
    for row in plan["routes"]:
        row["existed"] = Path(row["path"]).exists() or is_route_link(Path(row["path"]))
    journal(dest / "installation-plan.json", plan)  # durable BEFORE any route mutation
    installed = []
    try:
        for index, row in enumerate(plan["routes"]):
            target, backup = Path(row["path"]), Path(row["backup"])
            target.parent.mkdir(parents=True, exist_ok=True)
            backup.parent.mkdir(parents=True, exist_ok=True)
            if backup.exists() or is_route_link(backup):
                raise FileExistsError(str(backup))
            if target.exists() or is_route_link(target):
                target.rename(backup)  # symlink/junction itself, never its referent
            installed.append(row)
            link_route(target, dest / "skills/stata-workbench-shared-session")
            journal(dest / ("route-%d.json" % index), row)
        journal(dest / "installation.json", plan)
    except Exception as error:
        rollback = []
        for row in reversed(installed):
            target, backup = Path(row["path"]), Path(row["backup"])
            try:
                # Remove ONLY our exact newly installed link/junction, never arbitrary data.
                if same_route_target(target, dest / "skills/stata-workbench-shared-session"):
                    unlink_route(target)
                if backup.exists() or is_route_link(backup):
                    if target.exists() or is_route_link(target):
                        raise RuntimeError("route concurrently changed; preserve both paths")
                    backup.rename(target)
                rollback.append({"path": str(target), "restored": True})
            except Exception as restoration:
                rollback.append({"path": str(target), "restored": False, "error": repr(restoration)})
        journal(dest / "installation-failure.json", {"error": repr(error), "rollback": rollback})
        raise
    return plan


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--prefix", type=Path, required=True)
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    print(json.dumps(install(a.prefix, Path.home(), a.apply), indent=2))
