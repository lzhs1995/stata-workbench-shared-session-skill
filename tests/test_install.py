import importlib.util
from pathlib import Path
import tempfile
import unittest
import json
import shutil
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("installer", Path(__file__).resolve().parents[1] / "scripts/install.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        # Synthetic reviewed record only; never mutate/install the real pending candidate.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        source = Path(tmp.name)
        real = installer.ROOT
        shutil.copytree(real / "skills", source / "skills")
        shutil.copytree(real / "scripts", source / "scripts")
        record = json.loads((real / "runtime-compatibility.json").read_bytes())
        record["compatibilityStatus"] = "pinned"
        record["runtime"].update(tag="v0.2.2", commit="a"*40, bundleSha256="b"*64, vsixSha256="c"*64)
        record["acceptance"].update(status="reviewed", evidence="synthetic test only; no live acceptance")
        (source / "runtime-compatibility.json").write_text(json.dumps(record))
        patcher = patch.object(installer, "ROOT", source)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_dry_run_does_not_create_routes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = installer.install(root / "store", root, False)
            self.assertFalse((root / "store").exists())
            self.assertFalse(plan["runtimeTouched"])

    def test_preserves_files_and_symlink_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            claude = root / ".claude/skills/stata-workbench-shared-session"
            claude.mkdir(parents=True); (claude / "SKILL.md").write_text("original")
            agents = root / ".agents/skills/stata-workbench-shared-session"
            agents.parent.mkdir(parents=True); installer.link_route(agents, claude)
            plan = installer.install(root / "store", root, True)
            self.assertEqual((Path(plan["routes"][0]["backup"]) / "SKILL.md").read_text(), "original")
            self.assertTrue(installer.is_route_link(Path(plan["routes"][1]["backup"])))
            self.assertEqual(claude.resolve(), agents.resolve())
            installed = claude.resolve() / "scripts"
            self.assertTrue((installed / "runtime_compatibility.py").is_file())
            self.assertTrue((installed / "stata_route_advisor.py").is_file())
            for name in ("completion_check.py", "empirical_trace.py", "rc745_receipt_check.py"):
                self.assertFalse((installed / name).exists(), name)
            self.assertEqual(plan["runtime"], "v0.2.2")
            self.assertFalse(plan["compatibility"]["pinsVerified"])
            expected_record = json.loads((installer.ROOT / "runtime-compatibility.json").read_bytes())
            installed_record = json.loads((claude.resolve() / "runtime-compatibility.json").read_bytes())
            self.assertEqual(installed_record, expected_record)
            self.assertEqual(installed_record["skillVersion"], plan["version"])
            self.assertEqual(json.loads((Path(plan["destination"]) / "runtime-compatibility.json").read_bytes()), expected_record)
            for row in plan["routes"]:
                backup = Path(row["backup"])
                self.assertTrue(backup.is_relative_to((root / "store").resolve()), backup)
                siblings = [p.name for p in Path(row["path"]).parent.iterdir()]
                self.assertEqual(siblings, ["stata-workbench-shared-session"], siblings)
            with self.assertRaises(FileExistsError):
                installer.install(root / "store", root, True)

    def test_partial_failure_restores_original_routes_with_durable_journal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            route = root / ".claude/skills/stata-workbench-shared-session"
            route.mkdir(parents=True); (route / "SKILL.md").write_text("original")
            old = Path.symlink_to
            def fail_agents(path, *args, **kwargs):
                if ".agents" in path.parts:
                    raise OSError("injected route failure")
                return old(path, *args, **kwargs)
            with patch.object(Path, "symlink_to", fail_agents):
                with self.assertRaises(OSError):
                    installer.install(root / "store", root, True)
            self.assertEqual((route / "SKILL.md").read_text(), "original")
            self.assertFalse(installer.is_route_link(route))
            dest = next(p for p in (root / "store").iterdir() if p.name != "route-backups")
            self.assertTrue((dest / "installation-plan.json").is_file())
            self.assertTrue((dest / "installation-failure.json").is_file())
            self.assertFalse((dest / "installation.json").exists())

    def test_pending_refuses_before_destination_or_existing_route_changes(self):
        record = json.loads((installer.ROOT / "runtime-compatibility.json").read_bytes())
        record["compatibilityStatus"] = "pending"
        record["runtime"]["commit"] = None
        (installer.ROOT / "runtime-compatibility.json").write_text(json.dumps(record))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            route = root / ".codex/skills/stata-workbench-shared-session"
            route.mkdir(parents=True)
            (route / "SKILL.md").write_text("keep original")
            plan = installer.install(root / "store", root)
            self.assertFalse(plan["compatibility"]["installationAllowed"])
            self.assertFalse(plan["compatibility"]["pinsVerified"])
            with self.assertRaisesRegex(ValueError, "COMPATIBILITY_PENDING"):
                installer.install(root / "store", root, True)
            self.assertFalse((root / "store").exists())
            self.assertEqual((route / "SKILL.md").read_text(), "keep original")


if __name__ == "__main__":
    unittest.main()
