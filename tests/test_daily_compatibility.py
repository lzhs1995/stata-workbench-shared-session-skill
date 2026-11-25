import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("compatibility", ROOT / "scripts/runtime_compatibility.py")
compat = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compat)


class DailyCompatibility(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((ROOT / "runtime-compatibility.json").read_bytes())
        # Keep pending negative fixtures valid after the supervisor pins release bytes.
        self.record["compatibilityStatus"] = "pending"
        self.record["runtime"].update({name: None for name in compat.PIN_FIELDS})
        self.record["acceptance"].update(status="pending", evidence=None)

    def test_repository_manifest_is_well_formed_without_claiming_verification(self):
        result = compat.report(json.loads((ROOT / "runtime-compatibility.json").read_bytes()))
        self.assertTrue(result["manifestValid"], result)
        self.assertFalse(result["pinsVerified"])

    def pinned(self):
        record = copy.deepcopy(self.record)
        record["compatibilityStatus"] = "pinned"
        record["runtime"].update(tag="v0.2.1", commit="a"*40, bundleSha256="b"*64, vsixSha256="c"*64)
        record["acceptance"].update(status="reviewed", evidence="synthetic only")
        return record

    def test_candidate_is_valid_but_not_installable_or_verified(self):
        result = compat.report(self.record)
        self.assertTrue(result["manifestValid"], result)
        self.assertFalse(result["installationAllowed"])
        self.assertFalse(result["pinsVerified"])
        self.assertEqual(set(result["pendingFields"]), {"runtime."+x for x in compat.PIN_FIELDS})

    def test_pinned_label_cannot_replace_missing_values(self):
        self.record["compatibilityStatus"] = "pinned"
        result = compat.report(self.record)
        self.assertFalse(result["installationAllowed"])
        self.assertIn("PINNED_WITH_MISSING_FIELDS", result["problems"])

    def test_pending_cannot_become_allowed_just_by_adding_hashes(self):
        record = self.pinned(); record["compatibilityStatus"] = "pending"
        self.assertFalse(compat.report(record)["installationAllowed"])

    def test_well_formed_record_is_not_actual_pin_verification(self):
        result = compat.report(self.pinned())
        self.assertTrue(result["installationAllowed"])
        self.assertFalse(result["pinsVerified"])

    def test_malformed_zero_or_missing_pin_refused(self):
        for field in compat.PIN_FIELDS:
            for bad in (None, "", "pending", "0"*(40 if field == "commit" else 64)):
                with self.subTest(field=field, bad=bad):
                    record=self.pinned();record["runtime"][field]=bad
                    self.assertFalse(compat.report(record)["installationAllowed"])

    def test_old_runtime_id_route_or_limit_refused(self):
        for field, bad in (("extensionId", "lzhs1995.stata-workbench-next"), ("version", "0.1.3-rc.7.45")):
            record=self.pinned();record["runtime"][field]=bad
            self.assertFalse(compat.report(record)["installationAllowed"])
        for field,bad in (("path", "tools/shared_stata.py"), ("maxSessions",5), ("stateRoot", "~/.stata-workbench-next"), ("commands", ["run"])):
            record=self.pinned();record["agentRoute"][field]=bad
            self.assertFalse(compat.report(record)["installationAllowed"])

    def test_dev10_refuses_previous_and_unreviewed_runtime_versions(self):
        for version in ("0.2.0", "0.2.2", "0.3.0"):
            with self.subTest(version=version):
                record = self.pinned()
                record["runtime"].update(version=version, tag="v" + version)
                result = compat.report(record)
                self.assertFalse(result["installationAllowed"])
                self.assertIn("WRONG_RUNTIME_IDENTITY", result["problems"])

    def test_acceptance_must_be_reviewed_and_have_evidence(self):
        for field,bad in (("status", "pending"),("evidence",None),("evidence"," ")):
            record=self.pinned();record["acceptance"][field]=bad
            self.assertFalse(compat.report(record)["installationAllowed"])
