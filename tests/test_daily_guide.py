import importlib.util
import json
import os
from pathlib import Path
import tempfile
import shutil
import hashlib
import subprocess
import unittest
from test_runtime_contract_check import make_runtime

ROOT = Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("daily_gate",ROOT/"scripts/runtime_contract_check.py")
gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)

# Synthetic parser for negative controls. The optional actual-source test uses
# only the real argparse construction slice, never imports or runs the client.
PARSER = r'''
import argparse
from pathlib import Path
def main(argv=None):
    parser=argparse.ArgumentParser()
    parser.add_argument("--state-root",type=Path)
    commands=parser.add_subparsers(dest="command",required=True)
    commands.add_parser("sessions")
    status=commands.add_parser("status")
    status.add_argument("--session");status.add_argument("--workflow")
    run=commands.add_parser("run")
    run.add_argument("--session",required=True);run.add_argument("--file",required=True)
    run.add_argument("--cwd",required=True);run.add_argument("--workflow-dir",required=True)
    run.add_argument("--agent-name",required=True)
    for name in ("stop","reconcile","continue","propose-edit"):
        command=commands.add_parser(name);command.add_argument("--workflow",required=True)
        if name in ("stop","continue"):command.add_argument("--user-action",required=True)
        if name=="continue":
            command.add_argument("--file",required=True);command.add_argument("--workflow-dir",required=True)
        if name=="propose-edit":
            command.add_argument("--content-file");command.add_argument("--reason",required=True)
            command.add_argument("--review-timeout",type=int,default=120)
        if name=="reconcile":command.add_argument("--proposal-id")
    args=parser.parse_args(argv)
    raise RuntimeError("dispatch must never run in a guide check")
'''


class DailyGuide(unittest.TestCase):
    def files(self):
        return sorted((ROOT/"skills").rglob("*.md"))+sorted(ROOT.glob("README*.md"))+sorted(ROOT.glob("AGENTS*.md"))

    def test_current_examples_cover_seven_commands_and_do_not_dispatch(self):
        with tempfile.TemporaryDirectory() as d:
            agent=Path(d)/"agent.py";agent.write_text(PARSER)
            result=gate.daily_examples(self.files(),agent)
            self.assertFalse(result["problems"],result)
            self.assertEqual(set(result["commands"]),gate._compatibility.COMMANDS)
            self.assertGreaterEqual(result["examplesChecked"],10)

    def test_invented_flags_missing_stage_or_status_identity_fail(self):
        for command in ("continue --workflow /w --workflow-dir /new --user-action yes",
                        "status", "run --session A --file /a --cwd /p --workflow-dir /w --agent-name Codex --resume-from 4"):
            with self.subTest(command=command),tempfile.TemporaryDirectory() as d:
                agent=Path(d)/"agent.py";agent.write_text(PARSER)
                doc=Path(d)/"bad.md";doc.write_text('```sh\npython3 -B "$WB_AGENT" '+command+'\n```\n')
                result=gate.daily_examples(self.files()+[doc],agent)
                self.assertIn("INVALID_DAILY_EXAMPLE",{x["problem"] for x in result["problems"]})

    def test_missing_command_coverage_fails(self):
        with tempfile.TemporaryDirectory() as d:
            agent=Path(d)/"agent.py";agent.write_text(PARSER)
            self.assertTrue(gate.daily_examples([],agent)["problems"])

    def test_unexpected_parser_code_is_not_executed(self):
        with tempfile.TemporaryDirectory() as d:
            agent=Path(d)/"agent.py";agent.write_text(PARSER.replace('    args=parser.parse_args(argv)', '    dangerous()\n    args=parser.parse_args(argv)'))
            with self.assertRaisesRegex(ValueError,"unexpected executable"):
                gate.daily_examples(self.files(),agent)

    def test_pending_full_gate_cannot_report_pin_pass(self):
        with tempfile.TemporaryDirectory() as d:
            runtime=Path(d)/"runtime";make_runtime(runtime)
            skill=Path(d)/"skill"
            shutil.copytree(ROOT/"skills",skill/"skills")
            shutil.copytree(ROOT/"scripts",skill/"scripts")
            record=json.loads((ROOT/"runtime-compatibility.json").read_bytes())
            record["compatibilityStatus"]="pending"
            record["runtime"].update({name:None for name in gate._compatibility.PIN_FIELDS})
            (skill/"runtime-compatibility.json").write_text(json.dumps(record))
            package=json.loads((runtime/"package.json").read_text());package.update(publisher="lzhs1995",name="stata-workbench-shared-session",version="0.2.0")
            package["contributes"]["commands"].append({"command":"stata-workbench.startSession"})
            (runtime/"package.json").write_text(json.dumps(package))
            (runtime/"tools/workbench_agent.py").write_text(PARSER)
            result=gate.check(skill,runtime)
            self.assertEqual(result["verdict"],"FAIL")
            self.assertFalse(result["pinsVerified"])
            self.assertIn("COMPATIBILITY_PENDING_OR_INVALID",{x["problem"] for x in result["problems"]})

    def test_full_pins_require_git_tag_exact_bundle_and_vsix(self):
        with tempfile.TemporaryDirectory() as d:
            runtime=Path(d)/"runtime";bundle_sha=make_runtime(runtime)
            package={"publisher":"lzhs1995","name":"stata-workbench-shared-session","version":"0.2.0",
                     "contributes":{"commands":[{"command":"stata-workbench.startSession"}]}}
            (runtime/"package.json").write_text(json.dumps(package))
            (runtime/"tools/workbench_agent.py").write_text(PARSER)
            client=runtime/"tools/verified_workbench.py"
            client.write_text(client.read_text().replace('VERSION = "9.9.9"','VERSION = "0.2.0"'))
            git=["git","-C",str(runtime),"-c","user.name=synthetic","-c","user.email=test@example.invalid"]
            subprocess.run(git+["init","-q"],check=True)
            subprocess.run(git+["add","-A"],check=True)
            subprocess.run(git+["commit","-q","-m","synthetic"],check=True)
            subprocess.run(git+["tag","v0.2.0"],check=True)
            head=subprocess.check_output(git+["rev-parse","HEAD"],text=True).strip()
            skill=Path(d)/"skill"
            shutil.copytree(ROOT/"skills",skill/"skills")
            shutil.copytree(ROOT/"scripts",skill/"scripts")
            vsix=Path(d)/"synthetic.vsix";vsix.write_bytes(b"synthetic pin input; not an installable extension")
            record=json.loads((ROOT/"runtime-compatibility.json").read_bytes())
            record["compatibilityStatus"]="pinned"
            record["runtime"].update(tag="v0.2.0",commit=head,bundleSha256=bundle_sha,vsixSha256=hashlib.sha256(vsix.read_bytes()).hexdigest())
            record["acceptance"].update(status="reviewed",evidence="synthetic pin checks, not live acceptance")
            (skill/"runtime-compatibility.json").write_text(json.dumps(record))
            result=gate.check(skill,runtime,vsix)
            self.assertEqual(result["verdict"],"PASS",result)
            self.assertTrue(result["pinsVerified"])
            self.assertEqual(result["notChecked"],[])
            self.assertEqual(gate.check(skill,runtime)["verdict"],"FAIL","missing VSIX is never final verified")
            vsix.write_bytes(b"changed")
            result=gate.check(skill,runtime,vsix)
            self.assertFalse(result["pins"]["vsixSha256MatchesFile"])
            self.assertFalse(result["pinsVerified"])
            subprocess.run(git+["tag","-d","v0.2.0"],check=True,stdout=subprocess.DEVNULL)
            result=gate.check(skill,runtime,vsix)
            self.assertFalse(result["pins"]["tagCommitMatches"])

    @unittest.skipUnless(os.environ.get("STATA_WORKBENCH_DAILY_SOURCE"),"actual daily source not supplied; no build verification implied")
    def test_actual_candidate_parser_and_current_guide(self):
        result=gate.check(ROOT,Path(os.environ["STATA_WORKBENCH_DAILY_SOURCE"]),guide_only=True)
        self.assertEqual(result["verdict"],"GUIDE_ONLY_PASS",result)
        self.assertFalse(result["pinsVerified"])
