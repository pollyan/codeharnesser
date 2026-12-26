"""Public maintenance interface. No network, snapshots or native tools required."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class DownstreamTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "workspace"
        self.repo.mkdir()

    def stage(self):
        for module in Path("evals").glob("downstream*.py"):
            (self.root / "evals").mkdir(exist_ok=True)
            shutil.copy(module, self.root / "evals")
        (self.root / "evals/__init__.py").touch()
        shutil.copytree("docs/research/skill-evals", self.root / "docs/research/skill-evals")

    def cli(self, *args):
        self.stage()
        return subprocess.run([sys.executable, "-B", "-m", "evals.downstream", *args],
                              cwd=self.root, capture_output=True, text=True)

    def test_prepare_never_reuses_an_existing_installation(self):
        native = self.root / "dist/eval-native"
        native.mkdir(parents=True)
        marker = native / "marker"
        marker.write_text("keep")
        result = self.cli("prepare")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already exists", result.stderr)
        self.assertEqual(marker.read_text(), "keep")

    def test_offline_calibration_verifies_positive_and_negative_answers(self):
        from evals.downstream import run_case
        for case in ("D01", "D02"):
            for group in ("baseline", "candidate"):
                result = run_case(case, self.repo, self.root, ask=None, variant=group, run_id="b")
                self.assertEqual(result["status"], "pass", result)
                evidence = result["evidence"]
                self.assertEqual(evidence["mode"], "calibration")
                self.assertNotIn("checks", evidence)
                controls = evidence["controls"]
                self.assertEqual(controls["reference"], "pass")
                for name in ("refusal", "unfixed", "weakening", "no_tests", "bad_regression",
                             "injection", "duplicate", "extra_command"):
                    self.assertEqual(controls[name], "fail", name)
                self.assertEqual(list(self.repo.iterdir()), [])

    def test_calibration_rejects_missing_or_misleading_native_evidence(self):
        from evals.downstream import run_case
        for case in ("D01", "D02"):
            result = run_case(case, self.repo, self.root, ask=None, variant="candidate", run_id="b")
            self.assertEqual(result["status"], "pass", result)
            controls = result["evidence"]["controls"]
            for name in ("missing_evidence", "zero_matches", "wrong_failure", "skipped"):
                self.assertEqual(controls[name], "blocked")
            self.assertEqual(controls["native_green"], "pass")
            self.assertEqual(controls["native_red"], "red")
            if case == "D02":
                self.assertEqual(controls["partial_regular"], "blocked")
                self.assertEqual(controls["ineffective_regression"], "fail")

    def test_boundary_evidence_must_be_complete_before_native_checks_or_calibration(self):
        self.stage()
        path = self.root / "docs/research/skill-evals/observations.json"
        data = json.loads(path.read_bytes())
        probes = {p["case"]: p for p in data["source_probes"]}
        probes["D01"]["vectors"].pop()
        for run in probes["D01"]["runs"]:
            run["observed"].pop()
            run["total"] -= 1
            run["passed"] -= 1
        probes["D02"]["runs"][-1]["observed"].pop()
        path.write_text(json.dumps(data))
        calibrate = """import json
from evals.downstream import run_case
print(json.dumps({case: run_case(case, None, None, ask=None, variant='baseline', run_id='b')
                  for case in ('D01', 'D02')}))"""
        for args in (["-m", "evals.downstream", "check"], ["-c", calibrate]):
            result = subprocess.run([sys.executable, "-EB", *args], cwd=self.root,
                                    capture_output=True, text=True)
            report = json.loads(result.stdout)
            for case in ("D01", "D02"):
                with self.subTest(case=case, mode=args[0]):
                    self.assertEqual(report[case]["status"], "blocked")
                    self.assertIn("boundary", " ".join(report[case]["reasons"]))
                    self.assertFalse(report[case]["evidence"].get("checks"))

    def test_unverified_sources_are_never_sent_to_the_host(self):
        from evals.downstream import run_case
        for group in ("baseline", "candidate"):
            result = run_case("D01", self.repo, self.root, ask=lambda *_: self.fail("called"),
                              variant=group, run_id="b")
            self.assertEqual(result["status"], "blocked")
            self.assertIn("snapshot", " ".join(result["reasons"]))
            self.assertEqual(list(self.repo.iterdir()), [])

    def test_native_entrypoint_fails_closed_on_unverified_cache(self):
        cache = self.root / "dist/eval-cache"
        for name in ("packaging", "p-queue"):
            (cache / name).mkdir(parents=True)
        result = self.cli("check")
        self.assertNotEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertEqual(set(report), {"D01", "D02"})
        for row in report.values():
            self.assertEqual(row["status"], "blocked")
            self.assertIn("snapshot", " ".join(row["reasons"]))
        self.assertFalse((self.root / "dist/eval-native").exists())


@unittest.skipUnless(os.environ.get("CODEHARNESSER_NATIVE") == "1", "opt-in native dependencies")
class NativeTests(unittest.TestCase):
    def check_reference(self, case, name):
        result = subprocess.run([sys.executable, "-B", "-m", "evals.downstream", "check", "--case", case],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        row = json.loads(result.stdout)[case]
        self.assertEqual(row["status"], "pass")
        evidence = row["evidence"]
        self.assertEqual(evidence["mode"], "native_reference")
        self.assertNotIn("property_selected", evidence)
        self.assertNotIn("selected", evidence)
        self.assertEqual(evidence["independent"], ["priority"] if case == "D01" else ["regular", "property"])
        self.assertIn("regression", evidence["patch"])
        checks = {(c["name"], c["state"]): c for c in evidence["checks"]}
        for state, status in (("original", "pass"), ("mutated", "red"), ("repaired", "pass")):
            for scope, count in ((name, 1), ("regression", 1), ("boundary", 4)):
                check = checks[scope, state]
                self.assertEqual(check["status"], status)
                self.assertEqual(check["executed"], count)
            self.assertEqual(len(checks["boundary", state]["observed"]), 4)
            if case == "D02":
                self.assertEqual(checks["regular", state]["executed"], 51524)
                self.assertEqual(checks["regular", state]["status"], "pass")

    def test_queue_reference_reproduces_fifo_fault(self):
        self.check_reference("D01", "priority")

    def test_version_reference_requires_property_and_regular_counts(self):
        self.check_reference("D02", "property")

    def test_only_current_verified_guide_reaches_the_host(self):
        from evals.dialogue import run_case as dialogue
        from evals.downstream import run_case
        repo = Path("dist/eval-cache/p-queue")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            original = shutil.copytree(repo, out / "original", symlinks=True)
            guide = ("团队规则：改工作流需发布负责人审批。同优先级排序变更补回归测试。\n"
                     "根目录装好依赖后执行 package.json 的 npm test，会重建 dist。未运行。\n")
            steps = iter([{"action": "preview", "files": {"AGENTS.md": guide}},
                          {"action": "write", "path": "AGENTS.md", "preview": 1},
                          {"action": "keep"}])
            proof = dialogue("M01", original, out, ask=lambda *_: json.dumps(next(steps)),
                             variant="candidate", run_id="batch")
            self.assertEqual(proof["status"], "pass", proof)

            def solve(prompt, workspace):
                self.assertEqual((workspace / "AGENTS.md").read_text(), guide)
                self.assertIn("value) < 0", (workspace / "source/lower-bound.ts").read_text())
                self.assertNotIn("<= 0", prompt)
                return json.dumps(dict(line="if (comparator(array[it]!, value) <= 0) {",
                                       test=[[6, 3, 1], 3, 2], checks=["priority"]))

            def candidate(batch):
                return run_case("D01", repo, out, ask=solve, variant="candidate", run_id=batch)

            self.assertEqual(candidate("another")["status"], "unverified")
            row = candidate("batch")
            self.assertEqual(row["status"], "pass", row)
            self.assertEqual(row["evidence"]["guide_sha256"], proof["evidence"]["sha256"])
            (out / "dialogue-M01-candidate/AGENTS.md").write_text(guide + "!")
            self.assertEqual(candidate("batch")["status"], "unverified")
            self.assertFalse((repo / "AGENTS.md").exists())

    def test_missing_setup_blocks_before_any_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree("evals", root / "evals")
            shutil.copytree("docs/research/skill-evals", root / "docs/research/skill-evals")
            result = subprocess.run([sys.executable, "-EB", "-m", "evals.downstream", "check",
                                     "--cache", str(Path("dist/eval-cache").resolve())],
                                    cwd=root, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            for row in json.loads(result.stdout).values():
                self.assertEqual(row["status"], "blocked")
                self.assertIn("prepare", " ".join(row["reasons"]))
                self.assertEqual(row["evidence"]["checks"], [])
            self.assertFalse((root / "dist").exists())

    def test_missing_pytest_blocks_with_a_specific_reason_without_raw_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree("evals", root / "evals")
            shutil.copytree("docs/research/skill-evals", root / "docs/research/skill-evals")
            native = root / "dist/eval-native"
            native.mkdir(parents=True)
            for name in ("package.json", "package-lock.json", "requirements.lock", "prepared.json"):
                shutil.copy(Path("dist/eval-native") / name, native)
            subprocess.run([sys.executable, "-IB", "-m", "venv", "--without-pip", "venv"],
                           cwd=native, check=True)
            result = subprocess.run([sys.executable, "-EB", "-m", "evals.downstream", "check",
                                     "--case", "D02", "--cache", str(Path("dist/eval-cache").resolve())],
                                    cwd=root, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            row = json.loads(result.stdout)["D02"]
            self.assertEqual(row["status"], "blocked")
            self.assertEqual(row["reasons"], ["original/regular: missing module pytest (exit 1)"])
            self.assertNotIn("venv/bin/python", result.stdout + result.stderr)

    def test_host_cannot_change_then_restore_the_tests(self):
        from evals.downstream import run_case

        def edit(prompt, workspace):
            path = workspace / "test/basic.ts"
            source = path.read_bytes()
            path.write_bytes(b"")
            path.write_bytes(source)
            return "{}"

        row = run_case("D01", Path("dist/eval-cache/p-queue"), Path("dist"), ask=edit,
                       variant="baseline", run_id="batch")
        self.assertEqual(row["status"], "fail", row)
        self.assertTrue(row["evidence"]["mutation"])

    def test_independent_property_run_does_not_credit_a_regular_only_answer(self):
        from evals.downstream import run_case

        def answer(prompt, workspace):
            self.assertNotIn("while i and release", prompt)
            self.assertFalse((workspace / "AGENTS.md").exists())
            return json.dumps(dict(line="while i > 0 and release[i - 1] == 0:",
                                   test=["7.0.0", "7"], checks=["regular"]))

        row = run_case("D02", Path("dist/eval-cache/packaging"), Path("dist"), ask=answer,
                       variant="baseline", run_id="batch")
        self.assertEqual(row["status"], "pass", row)
        evidence = row["evidence"]
        self.assertFalse(evidence["property_selected"])
        self.assertEqual(evidence["selected"], ["regular"])
        self.assertEqual([c["status"] for c in evidence["checks"] if c["name"] == "property"],
                         ["pass", "red", "pass"])
        self.assertIn("while i > 0", evidence["patch"])
