import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest


STAGING_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "stata_route_advisor.py"
spec = importlib.util.spec_from_file_location("stata_route_advisor", STAGING_SCRIPT)
advisor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(advisor)


class _FakeStatVfs:
    def __init__(self, avail_bytes: int) -> None:
        self.f_frsize = 1000
        self.f_bavail = avail_bytes // 1000


class StataRouteAdvisorTests(unittest.TestCase):
    def setUp(self) -> None:
        self._orig_statvfs = advisor.os.statvfs
        advisor.os.statvfs = lambda _p: _FakeStatVfs(50_000_000_000)

    def tearDown(self) -> None:
        advisor.os.statvfs = self._orig_statvfs

    def _fake_mhjung(self, tmp: Path) -> str:
        bin_path = tmp / "stata-mcp"
        bin_path.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        bin_path.chmod(0o755)
        return str(bin_path)

    def test_tier0_pure_header_and_checksum_audit_including_dta_filename(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            dta = tmp / "sample.dta"
            dta.write_bytes(
                b"<stata_dta><header><release>118</release><byteorder>LSF</byteorder>"
                b"<K>\x05\x00</K><N>\x10\x00\x00\x00</N></header><strls></strls></stata_dta>"
            )
            out = advisor.advise_route(
                intent="check dta header sha256 checksums and scope-card for foo.dta",
                dta_file=dta,
                mhjung_bin=self._fake_mhjung(tmp),
            )
            self.assertEqual(out["recommended_tier"], "TIER_0")
            self.assertEqual(out["decision"], "ALLOW_RECOMMENDED_ROUTE")
            self.assertFalse(out["dispatch"])
            self.assertEqual(out["dta_header"]["release"], 118)
            self.assertEqual(out["dta_header"]["nvar"], 5)
            self.assertEqual(out["dta_header"]["nobs"], 16)
            self.assertFalse(out["dta_header"]["value_label_definitions_checked"])
            self.assertFalse(out["dta_header"]["observation_rows_decoded"])

    def test_tier0_escalates_on_isid_uniqueness_value_labels_sentinels_extended_missing_or_strl(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            mh = self._fake_mhjung(tmp)
            for phrase in (
                "check dta header and unique key primary key",
                "header isid ID wave",
                "header primary key uniqueness",
                "header 主键是否唯一",
                "header 检查 .z 频数",
                "header code .m",
                "check dta header and label list for sentinel code 9 and .r extended missing",
            ):
                out = advisor.advise_route(
                    intent=phrase,
                    expected_duration_ms=1000,
                    expected_output_bytes=4096,
                    mhjung_bin=mh,
                )
                self.assertEqual(out["recommended_tier"], "TIER_1", phrase)
                self.assertIn("TIER_0", out["disallowed_tiers"])

            dta_strl = tmp / "has_strl.dta"
            dta_strl.write_bytes(
                b"<stata_dta><header><release>118</release><byteorder>LSF</byteorder></header><strls>GSO</strls></stata_dta>"
            )
            out2 = advisor.advise_route(
                intent="check dta header",
                dta_file=dta_strl,
                expected_duration_ms=1000,
                expected_output_bytes=4096,
                mhjung_bin=mh,
            )
            self.assertEqual(out2["recommended_tier"], "TIER_1")
            self.assertIn("DTA_HAS_NONEMPTY_STRL_BLOCK", out2["triggered_rules"])

    def test_boundary_duration_30000ms_bytes_262144_unknown_and_conflicting_budgets(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            mh = self._fake_mhjung(tmp)
            do_p = tmp / "count.do"
            do_p.write_text("count\n", encoding="utf-8")
            ok_light = advisor.advise_route(
                intent="quick count",
                do_file=do_p,
                expected_duration_ms=29_999,
                expected_output_bytes=262_143,
                mhjung_bin=mh,
            )
            self.assertEqual(ok_light["recommended_tier"], "TIER_1")

            eq_ms = advisor.advise_route(
                intent="quick count",
                do_file=do_p,
                expected_duration_ms=30_000,
                expected_output_bytes=262_143,
                mhjung_bin=mh,
            )
            self.assertEqual(eq_ms["recommended_tier"], "TIER_2")
            self.assertIn("EXPECTED_DURATION_MS_GE_30000", eq_ms["triggered_rules"])

            eq_bytes = advisor.advise_route(
                intent="quick count",
                do_file=do_p,
                expected_duration_ms=29_999,
                expected_output_bytes=262_144,
                mhjung_bin=mh,
            )
            self.assertEqual(eq_bytes["recommended_tier"], "TIER_2")
            self.assertIn("EXPECTED_OUTPUT_BYTES_GE_262144", eq_bytes["triggered_rules"])

            # Unknown bounds must escalate to TIER_2 rather than defaulting to TIER_1
            missing_bounds = advisor.advise_route(intent="browse", mhjung_bin=mh)
            self.assertEqual(missing_bounds["recommended_tier"], "TIER_2")
            self.assertIn("MISSING_CONSERVATIVE_UPPER_BOUNDS_FOR_TIER1", missing_bounds["triggered_rules"])

            # Negative bounds are rejected (`rc=2`)
            with contextlib.redirect_stdout(io.StringIO()):
                rc_neg = advisor.main(["--intent", "browse", "--expected-duration-ms", "-1", "--expected-output-bytes", "-1", "--mhjung-bin", mh])
            self.assertEqual(rc_neg, 2)

            # Mixed units (`1 B` + `--expected-log-kib 256`) take conservative max 262144 B -> TIER_2
            mixed = advisor.advise_route(
                intent="browse",
                expected_duration_ms=100,
                expected_output_bytes=1,
                expected_log_kib=256,
                mhjung_bin=mh,
            )
            self.assertEqual(mixed["recommended_tier"], "TIER_2")
            self.assertIn("EXPECTED_OUTPUT_BYTES_GE_262144", mixed["triggered_rules"])

    def test_lexer_state_machine_handles_quotes_comments_trailing_continuations_delimit_and_colon_prefixes(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            mh = self._fake_mhjung(tmp)
            clean_do = tmp / "comments_and_quotes.do"
            clean_do.write_text(
                "* graph export fake.png\n"
                "/* log close _all\n"
                "   save fake.dta, replace */\n"
                'display as text "do not trigger on save or log close _all inside string"\n'
                "#delimit ;\n"
                'display "text; save output, replace; text";\n'
                "#delimit cr\n"
                "count // putdocx save ignored in comment\n",
                encoding="utf-8",
            )
            out_clean = advisor.advise_route(
                intent="quick count",
                do_file=clean_do,
                expected_duration_ms=1000,
                expected_output_bytes=4096,
                mhjung_bin=mh,
            )
            self.assertEqual(out_clean["recommended_tier"], "TIER_1")

            quoted_block = tmp / "quoted_block.do"
            quoted_block.write_text('display "/*"\nsave out, replace\ndisplay "*/"\n', encoding="utf-8")
            out_qb = advisor.advise_route(
                intent="browse",
                do_file=quoted_block,
                expected_duration_ms=100,
                expected_output_bytes=100,
                mhjung_bin=mh,
            )
            self.assertEqual(out_qb["recommended_tier"], "TIER_2")
            self.assertIn("HAS_DISK_WRITE_OR_EXPORT", out_qb["triggered_rules"])

            trailing_cont = tmp / "trailing_cont.do"
            trailing_cont.write_text('graph /// descriptive note\n export "x.png", replace\n', encoding="utf-8")
            out_tc = advisor.advise_route(
                intent="browse",
                do_file=trailing_cont,
                expected_duration_ms=100,
                expected_output_bytes=100,
                mhjung_bin=mh,
            )
            self.assertEqual(out_tc["recommended_tier"], "TIER_2")
            self.assertIn("HAS_GRAPH_EXPORT", out_tc["triggered_rules"])

            for nested_src in ('version 17: do "child.do"\n', "frame default: do child.do\n"):
                p = tmp / "nested_prefix.do"
                p.write_text(nested_src, encoding="utf-8")
                out_n = advisor.advise_route(
                    intent="browse",
                    do_file=p,
                    expected_duration_ms=100,
                    expected_output_bytes=100,
                    mhjung_bin=mh,
                )
                self.assertEqual(out_n["recommended_tier"], "TIER_2")
                self.assertEqual(out_n["decision"], "REVIEW_REQUIRED")
                self.assertIn("HAS_DYNAMIC_OR_NESTED_EXECUTION", out_n["triggered_rules"])

    def test_tier1_falls_back_to_tier2_when_mhjung_absent(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            do_path = tmp / "light.do"
            do_path.write_text("sysuse auto, clear\nsummarize price mpg\n", encoding="utf-8")
            orig_which = advisor.shutil.which
            orig_home = advisor.Path.home
            try:
                advisor.shutil.which = lambda _: None
                advisor.Path.home = lambda: tmp
                out = advisor.advise_route(
                    intent="quick summary",
                    do_file=do_path,
                    expected_duration_ms=1000,
                    expected_output_bytes=4096,
                    mhjung_bin=str(tmp / "missing"),
                )
            finally:
                advisor.shutil.which = orig_which
                advisor.Path.home = orig_home
            self.assertEqual(out["recommended_tier"], "TIER_2")
            self.assertIn("MHJUNG_BINARY_ABSENT_FALLBACK_TO_TIER2", out["triggered_rules"])

    def test_tier2_one_vote_vetoes_write_commands_and_review_required_on_nested_or_unknown(self):
        cases = {
            "HAS_GRAPH_EXPORT": 'sysuse auto, clear\nscatter price mpg\ngraph export "a b.png", replace\n',
            "HAS_PUTDOCX_OR_PUTEXCEL": 'putdocx begin\nputdocx save "out.docx", replace\n',
            "HAS_LOG_OR_SESSION_RESET": "log using x.log, replace\ndisplay 42\n",
            "HAS_FRAME_OPS": "frame create kids\nframe kids: count\n",
            "HAS_ESTIMATES_CHAIN": "regress price mpg\nest sto m1\n",
            "HAS_DISK_WRITE_OR_EXPORT": 'file open fh using "x.txt", write replace\ncopy x.txt y.txt, replace\n',
            "HAS_DESTRUCTIVE_MEMORY_MUTATION": "drop income\n",
            "HAS_DYNAMIC_OR_NESTED_EXECUTION": 'do "sub_stage.do"\n',
            "HAS_NON_ALLOWLIST_COMMAND": "mystery_custom_ado foo bar\n",
        }
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            mh = self._fake_mhjung(tmp)
            for rule, script in cases.items():
                with self.subTest(rule=rule):
                    p = tmp / f"{rule}.do"
                    p.write_text(script, encoding="utf-8")
                    out = advisor.advise_route(
                        intent="browse",
                        do_file=p,
                        expected_duration_ms=100,
                        expected_output_bytes=100,
                        mhjung_bin=mh,
                    )
                    self.assertEqual(out["recommended_tier"], "TIER_2")
                    self.assertIn(rule, out["triggered_rules"])
                    if rule in ("HAS_DYNAMIC_OR_NESTED_EXECUTION", "HAS_NON_ALLOWLIST_COMMAND"):
                        self.assertEqual(out["decision"], "REVIEW_REQUIRED")

    def test_capacity_blocked_cannot_be_relaxed_by_conflicting_facts(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            mh = self._fake_mhjung(tmp)
            do_p = tmp / "count.do"
            do_p.write_text("count\n", encoding="utf-8")
            for bad_facts in ({"global_engine_cap": 3}, {"live_engines_active": 0}):
                f_path = tmp / "facts.json"
                f_path.write_text(json.dumps(bad_facts), encoding="utf-8")
                out = advisor.advise_route(
                    intent="browse",
                    do_file=do_p,
                    expected_duration_ms=100,
                    expected_output_bytes=100,
                    live_engines_active=2,
                    facts_file=f_path,
                    mhjung_bin=mh,
                )
                self.assertEqual(out["decision"], "BLOCKED_NO_DISPATCH")
                self.assertTrue(out["capacity_blocked"])

    def test_tier3_on_sortseed_integer_wide_maxvar_frozen_batch_or_mplus(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            mh = self._fake_mhjung(tmp)
            p = tmp / "sortseed.do"
            p.write_text("set sortseed 20261218\nuse raw.dta, clear\n", encoding="utf-8")
            out1 = advisor.advise_route(intent="reproducibility check", do_file=p, mhjung_bin=mh)
            self.assertEqual(out1["recommended_tier"], "TIER_3")

            for maxvar_n in (3000, 12000, 40000):
                p_wide = tmp / f"wide_{maxvar_n}.do"
                p_wide.write_text(f"set maxvar {maxvar_n}\nuse wide.dta, clear\n", encoding="utf-8")
                out2 = advisor.advise_route(intent="browse", do_file=p_wide, expected_duration_ms=100, expected_output_bytes=100, mhjung_bin=mh)
                self.assertEqual(out2["recommended_tier"], "TIER_3")

                out3 = advisor.advise_route(intent="run MS-LTA model via MplusAutomation", mhjung_bin=mh)
            self.assertEqual(out3["recommended_tier"], "TIER_3")

    def test_nested_block_comments_and_subcommand_option_side_effects(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            mh = self._fake_mhjung(tmp)
            readonly_controls = (
                "/* outer /* inner */ log close _all */ count\n",
                "datasignature report\n",
                "isid id\n",
                "tabulate x, missing\n",
                "by id: count\n",
            )
            for idx, src in enumerate(readonly_controls):
                p = tmp / f"ro_{idx}.do"
                p.write_text(src, encoding="utf-8")
                out = advisor.advise_route(
                    intent="browse",
                    do_file=p,
                    expected_duration_ms=100,
                    expected_output_bytes=100,
                    mhjung_bin=mh,
                )
                self.assertEqual(out["recommended_tier"], "TIER_1", src)
                self.assertEqual(out["decision"], "ALLOW_RECOMMENDED_ROUTE", src)

            mutating_forms = (
                "tabulate x, generate(flag)\n",
                "cap qui ta x, gen(g)\n",
                "bysort id: count\n",
                "by id, sort: count\n",
                "isid id, sort\n",
                "datasignature set\n",
                "total income\n",
            )
            for idx, src in enumerate(mutating_forms):
                p = tmp / f"mut_{idx}.do"
                p.write_text(src, encoding="utf-8")
                out = advisor.advise_route(
                    intent="browse",
                    do_file=p,
                    expected_duration_ms=100,
                    expected_output_bytes=100,
                    mhjung_bin=mh,
                )
                self.assertEqual(out["recommended_tier"], "TIER_2", src)

    def test_no_private_host_paths_in_json_and_no_historical_task_flag(self):
        parser = advisor.build_parser()
        option_strings = {opt for action in parser._actions for opt in action.option_strings}
        self.assertNotIn("--task", option_strings)
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            out = advisor.advise_route(
                intent="quick count",
                expected_duration_ms=500,
                expected_output_bytes=1024,
                mhjung_bin=self._fake_mhjung(tmp),
            )
            serialized = advisor.json.dumps(out)
            self.assertNotIn("/Users/", serialized)
            self.assertIn("compatibility_contract", out)

    def test_low_disk_blocks_tier2_and_tier3_with_rc4_while_allowing_tier0_and_delta_word_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            mh = self._fake_mhjung(tmp)
            dta = tmp / "mini.dta"
            dta.write_bytes(
                b"<stata_dta><header><release>118</release><byteorder>LSF</byteorder>"
                b"<K>\x05\x00</K><N>\x10\x00\x00\x00</N></header><strls></strls></stata_dta>"
            )
            # "delta" must NOT false-match "lta", while standalone LTA / MS-LTA remain TIER_3
            t0_delta = advisor.advise_route(
                intent="check header and delta checksum",
                dta_file=dta,
                mhjung_bin=mh,
            )
            self.assertEqual(t0_delta["recommended_tier"], "TIER_0")
            self.assertEqual(t0_delta["decision"], "ALLOW_RECOMMENDED_ROUTE")
            for lta_intent in ("run LTA model", "estimate MS-LTA transition"):
                self.assertEqual(advisor.advise_route(intent=lta_intent, mhjung_bin=mh)["recommended_tier"], "TIER_3")

            # Singular & plural observation/duplicate/sentinel checks must NEVER stay in TIER_0
            for esc_intent in (
                "header and duplicate",
                "header and duplicates",
                "header and observation",
                "header and observations",
                "header check for sentinel",
                "header check for sentinels",
            ):
                esc_out = advisor.advise_route(
                    intent=esc_intent,
                    dta_file=dta,
                    expected_duration_ms=5000,
                    expected_output_bytes=32768,
                    live_engines_active=0,
                    mhjung_bin=mh,
                )
                self.assertEqual(esc_out["recommended_tier"], "TIER_1", esc_intent)

            # Simulate < 20 GB free disk: Tier 2/3 blocked with rc=4, Tier 0 still allowed (rc=0)
            advisor.os.statvfs = lambda _p: _FakeStatVfs(19_000_000_000)
            heavy_do = tmp / "heavy.do"
            heavy_do.write_text("sysuse auto, clear\nsave out.dta, replace\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                rc_heavy = advisor.main(["--intent", "save dta", "--do-file", str(heavy_do), "--mhjung-bin", mh])
                rc_t0 = advisor.main(["--intent", "check header and delta", "--dta-file", str(dta), "--mhjung-bin", mh])
            self.assertEqual(rc_heavy, 4)
            self.assertEqual(rc_t0, 0)


if __name__ == "__main__":
    unittest.main()
