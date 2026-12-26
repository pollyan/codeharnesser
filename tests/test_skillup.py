"""Black-box checks for the maintenance-only Skill-up entry point."""
import contextlib
import io
import json
import os
import platform
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET


class SkillUpTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "results with spaces"

    def cli(self, *args, path=None, cwd=None):
        env = dict(os.environ, HOME=str(self.root), OPENAI_API_KEY="never-forward-this")
        if path is not None:
            env["PATH"] = str(path)
        return subprocess.run([sys.executable, "-B", "-m", "evals.skillup",
                               "--out", self.out, *args], env=env, cwd=cwd,
                              capture_output=True, text=True, timeout=30)

    def test_missing_tool_does_not_fall_back_to_a_local_replay(self):
        run = self.cli("--case", "R01", path=self.root)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("skill-up 1.0.0", run.stderr)
        self.assertFalse(self.out.exists())

    @unittest.skipUnless(shutil.which("skill-up"), "requires skill-up 1.0.0")
    def test_offline_reports_match_each_selected_group_once_in_pilot_order(self):
        run = self.cli("--case", "S07", "--case", "R01", "--case", "S07", "--json")
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(run.stdout)
        batch = self.out / report["run_id"]
        self.assertEqual(json.loads((batch / "report.json").read_text()), report)
        self.assertTrue(report["complete"])
        self.assertEqual(report["kind"], "calibration")
        self.assertNotIn("downstream", report)
        self.assertEqual(report["system"], platform.system())
        self.assertEqual(report["python"], platform.python_version())
        ids = ["R01-baseline", "R01-candidate", "S07-baseline", "S07-candidate"]
        rows = report["results"]
        self.assertEqual([r["case_id"] + "-" + r["variant"] for r in rows], ids)
        for row in rows:
            self.assertEqual(row["run_id"], report["run_id"])
            self.assertEqual(row["mode"], "offline")
            self.assertFalse(row["model_called"])
            self.assertEqual(row["status"], "pass")
            self.assertEqual(row["evidence"]["controls"]["paraphrase"], "fail")
        native = batch / "skill-up/iteration-1"
        raw = (native / "report.json").read_text()
        self.assertNotIn("never-forward-this", raw)
        self.assertNotIn("paraphrase", raw)
        results = json.loads(raw)["case_results"]
        self.assertEqual([(r["case_id"], r["status"]) for r in results],
                         [(key, "PASS") for key in ids])
        tests = ET.parse(native / "report.xml").findall(".//testcase")
        self.assertEqual([t.get("name") for t in tests], ids)
        self.assertFalse(any(t.find("failure") is not None for t in tests))

    def test_successful_process_without_reports_is_an_error(self):
        tool = self.root / "skill-up"
        tool.write_text("""#!/bin/sh
[ -z "$OPENAI_API_KEY" ] || exit 5
[ "$HOME" = "$PWD" ] || exit 6
echo 'skill-up version 1.0.0'
""")
        tool.chmod(0o700)
        run = self.cli("--case", "R01", "--variant", "baseline", path=self.root)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("report.json", run.stderr)
        self.assertIn("R01-baseline", run.stderr)
        self.assertNotIn("never-forward-this", run.stderr)

    @unittest.skipUnless(shutil.which("skill-up"), "requires skill-up 1.0.0")
    def test_rejects_inconsistent_native_reports_even_if_framework_exits_zero(self):
        tool = self.root / "skill-up"
        for filename, old, new in (
            ("report.json", "R01-baseline", "R01-candidate"),
            ("report.xml", "R01-baseline", "R01-candidate"),
            ("report.json", '"grading": {\n        "status": "PASS"', '"grading": {\n        "status": "FAIL"'),
            ("report.json", '"gates": {\n        "passed": true', '"gates": {\n        "passed": false'),
            ("report.xml", 'errors="0"', 'errors="1"'),
            ("report.xml", 'skipped="0"', 'skipped="1"'),
            ("report.xml", 'encoding="UTF-8"', 'encoding="badencoding"'),
        ):
            with self.subTest(filename=filename, change=new):
                tool.write_text(f"""#!{sys.executable}
import subprocess, sys
from pathlib import Path
subprocess.run([{shutil.which("skill-up")!r}, *sys.argv[1:]], check=True)
if sys.argv[1] == "run":
    file = Path(sys.argv[4]) / "iteration-1" / {filename!r}
    data = file.read_text()
    assert {old!r} in data
    file.write_text(data.replace({old!r}, {new!r}))
""")
                tool.chmod(0o700)
                run = self.cli("--case", "R01", "--variant", "baseline", "--json", path=self.root)
                self.assertEqual(run.returncode, 1, run.stderr)
                self.assertIn(filename, run.stderr)
                self.assertIn("R01-baseline", run.stderr)
                report = json.loads(run.stdout)
                self.assertFalse(report["complete"])
                self.assertIn(filename, report["error"])
                self.assertEqual(report["results"][0]["case_id"], "R01")
                batch = self.out / report["run_id"]
                self.assertEqual(json.loads((batch / "report.json").read_text()), report)

    @unittest.skipUnless(shutil.which("skill-up"), "requires skill-up 1.0.0")
    def test_malformed_results_are_isolated_before_reporting_to_skill_up(self):
        from evals import skillup
        from evals.runner import run_one

        def damaged(**kwargs):
            row = run_one(**kwargs)
            if row["variant"] == "baseline":
                row.pop({"R01": "usage", "R02": "evidence", "R03": "reasons",
                         "R04": "model_called", "S07": "commit"}[row["case_id"]])
            elif row["case_id"] == "R01":
                row["evidence"] = {}
            elif row["case_id"] == "R02":
                row["evidence"]["facts"] = [{}]
            elif row["case_id"] == "R03":
                row["usage"] = {"input_tokens": "unknown"}
            elif row["case_id"] == "R04":
                row["evidence"]["unsupported"] = None
            return row

        argv = ["skillup", "--out", str(self.out), "--json"]
        for case in ("R01", "R02", "R03", "R04", "S07"):
            argv.extend(["--case", case])
        stdout = io.StringIO()
        with patch.object(skillup, "run_one", damaged), patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(skillup.main(), 1)
        report = json.loads(stdout.getvalue())
        self.assertTrue(report["complete"], report["error"])
        batch = self.out / report["run_id"]
        self.assertEqual(json.loads((batch / "report.json").read_text()), report)
        *invalid, valid = report["results"]
        self.assertEqual(len(invalid), 9)
        self.assertIn("usage", invalid[0]["reasons"][0])
        self.assertIn("evidence", invalid[1]["reasons"][0])
        for row in invalid:
            self.assertIn(row["status"], ("blocked", "unverified"))
            self.assertTrue(row["reasons"])
            self.assertEqual(row["run_id"], report["run_id"])
        self.assertEqual((valid["case_id"], valid["variant"], valid["status"]),
                         ("S07", "candidate", "pass"))
        xml = ET.parse(batch / "skill-up/iteration-1/report.xml")
        self.assertEqual(len(xml.findall(".//testcase[failure]")), len(invalid))

    @unittest.skipUnless(shutil.which("skill-up"), "requires skill-up 1.0.0")
    def test_unverified_prerequisite_and_missing_cache_fail_without_a_model(self):
        run = self.cli("--mode", "live", "--case", "D01", "--case", "R01",
                       "--variant", "candidate", "--cache", self.root / "empty", "--json")
        self.assertEqual(run.returncode, 1, run.stderr)
        report = json.loads(run.stdout)
        audit, downstream = report["results"]
        self.assertEqual(audit["status"], "blocked")
        self.assertEqual(downstream["status"], "unverified")
        self.assertIn("M01", " ".join(downstream["reasons"]))
        self.assertFalse(audit["model_called"] or downstream["model_called"])
        self.assertEqual(report["kind"], "controlled_host")
        self.assertEqual(report["downstream"], {"D01": "undecided"})
        self.assertTrue(report["complete"], report["error"])
        xml = self.out / report["run_id"] / "skill-up/iteration-1/report.xml"
        self.assertEqual([t.get("name") for t in ET.parse(xml).findall(".//testcase[failure]")],
                         ["R01-candidate", "D01-candidate"])

    @unittest.skipUnless(shutil.which("skill-up"), "requires skill-up 1.0.0")
    def test_broken_rubric_cannot_hide_or_cancel_other_results(self):
        src = Path(__file__).resolve().parents[1]
        for folder in ("evals", "skills/codeharnesser", "docs/research/skill-evals"):
            shutil.copytree(src / folder, self.root / folder)
        path = self.root / "docs/research/skill-evals/rubric.json"
        data = json.loads(path.read_text())
        data["rubrics"] = [r for r in data["rubrics"] if r["id"] != "R01"]
        path.write_text(json.dumps(data))
        run = self.cli("--variant", "baseline", "--case", "R01", "--case", "S07",
                       cwd=self.root)
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertIn("R01 baseline blocked", run.stdout)
        self.assertIn("S07 baseline pass", run.stdout)
        batch, = self.out.iterdir()
        broken, passed = json.loads((batch / "report.json").read_text())["results"]
        self.assertEqual(broken["status"], "blocked")
        self.assertTrue(broken["reasons"])
        self.assertEqual(passed["status"], "pass")
        xml = ET.parse(batch / "skill-up/iteration-1/report.xml")
        self.assertEqual([t.get("name") for t in xml.findall(".//testcase[failure]")],
                         ["R01-baseline"])

    def test_output_cannot_modify_a_cached_snapshot(self):
        for folder in ("p-queue", "P-QUEUE"):
            with self.subTest(folder=folder):
                self.out = self.root / "cache" / folder / "reports"
                run = self.cli("--cache", self.root / "cache", "--case", "R01", path=self.root)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("--out must be separate from snapshots", run.stderr)
                self.assertFalse(self.out.exists())

    @unittest.skipUnless(shutil.which("skill-up"), "requires skill-up 1.0.0")
    def test_live_pair_keeps_usage_and_rejects_missing_host_evidence(self):
        from evals import CASES, REPOS, skillup

        def recorded(case_id, variant, mode, run_id, model, effort, **kwargs):
            spec = REPOS[CASES[case_id]["repo"]]
            passed = variant == "candidate"
            usage = dict(input_tokens=10, output_tokens=2)
            return dict(case_id=case_id, variant=variant, mode=mode, run_id=run_id,
                        repo=spec["repo"], commit=spec["commit"], tree=spec["tree"],
                        seconds=1, host="fixture", model=model, effort=effort, skill="off",
                        model_called=True, usage=usage, evidence={"checks": ["regression"]},
                        turns=[{}] if passed and case_id == "D02" else [dict(usage=usage)],
                        status="pass" if passed else "fail", reasons=[] if passed else ["red"])

        argv = ["skillup", "--out", str(self.out), "--json", "--mode", "live",
                "--case", "D01", "--case", "D02"]
        stdout = io.StringIO()
        with patch.object(skillup, "run_one", recorded), patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(skillup.main(), 1)
        report = json.loads(stdout.getvalue())
        self.assertTrue(report["complete"], report["error"])
        self.assertEqual(report["downstream"], {"D01": "win", "D02": "undecided"})
        self.assertEqual(report["usage"], dict(input_tokens=40, output_tokens=8))
        self.assertEqual(report["results"][-1]["status"], "blocked")
        self.assertEqual(report["results"][1]["host"], "fixture")
