"""Maintenance CLI. No network or credentials needed."""
import json
import os
import tarfile
from pathlib import Path
import subprocess
import sys
import shutil
import tempfile
import unittest


def cli(*args, env=None, cwd=None):
    return subprocess.run([sys.executable, "-B", "-m", "evals", *args],
                          text=True, capture_output=True, env=env, cwd=cwd)


class EvalTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)

    def copy_pilot(self):
        for folder in ("evals", "skills", "docs/research/skill-evals"):
            shutil.copytree(folder, self.root / folder)
        return self.root / "docs/research/skill-evals"

    def test_missing_rubric_blocks_one_case_without_stopping_the_batch(self):
        path = self.copy_pilot() / "rubric.json"
        data = json.loads(path.read_text())
        data["rubrics"] = [r for r in data["rubrics"] if r["id"] != "R01"]
        path.write_text(json.dumps(data))
        run = cli("run", "--json", "--variant", "baseline", "--case", "R01",
                  "--case", "S07", cwd=self.root)
        self.assertEqual(run.returncode, 1)
        self.assertNotIn("Traceback", run.stderr)
        report = json.loads(run.stdout)
        broken, following = report["results"]
        self.assertEqual((broken["case_id"], broken["status"]), ("R01", "blocked"))
        self.assertEqual(broken["reasons"], ["missing case data or rubric"])
        self.assertEqual((following["case_id"], following["status"]), ("S07", "pass"))
        path = self.root / "dist/eval-runs" / report["run_id"] / "report.json"
        self.assertEqual(json.loads(path.read_text()), report)

    def test_downstream_observations_affect_manifest_identity(self):
        path = self.copy_pilot() / "observations.json"

        def report():
            run = cli("run", "--json", "--variant", "baseline", "--case", "R01", cwd=self.root)
            self.assertEqual(run.returncode, 0, run.stderr)
            return json.loads(run.stdout)

        before = report()
        data = json.loads(path.read_text())
        data["source_probes"][0]["runtime"] = "other-runtime"
        path.write_text(json.dumps(data))
        after = report()
        self.assertEqual(before["evaluator_sha256"], after["evaluator_sha256"])
        self.assertNotEqual(before["manifest_sha256"], after["manifest_sha256"])

    def test_pilot_selection(self):
        result = cli("list", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        cases = json.loads(result.stdout)
        self.assertEqual([c["id"] for c in cases],
                         "R01 R02 R03 R04 S05 S07 M01 M02 D01 D02".split())
        self.assertEqual(len({c["commit"] for c in cases}), 4)
        self.assertNotIn("expect", result.stdout)
        self.assertNotEqual(cli("list", "--case", "R05").returncode, 0)

    def test_prepare_refuses_existing_cache_pollution(self):
        (self.root / "p-queue").mkdir()
        (self.root / "p-queue/package.json").write_text("tampered")
        result = cli("prepare", "--cache", self.root, "--case", "R01")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("package.json", result.stderr)
        self.assertEqual((self.root / "p-queue/package.json").read_text(), "tampered")

    def test_self_referencing_snapshot_link_is_reported_as_blocked(self):
        cache = self.root / "cache"
        repo = cache / "p-queue"
        repo.mkdir(parents=True)
        (repo / "link").symlink_to("link")
        result = cli("run", "--mode", "live", "--case", "R01", "--cache", cache,
                     "--out", self.root, "--json")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Traceback", result.stderr)
        for row in json.loads(result.stdout)["results"]:
            self.assertEqual(row["status"], "blocked")
            self.assertIn("unsafe link", " ".join(row["reasons"]))

    def test_foreign_commit_archive_is_rejected_before_extracting(self):
        with tarfile.open(self.root / "archive", "w:gz", pax_headers={"comment": "wrong"}) as tar:
            tar.addfile(tarfile.TarInfo("../escaped"))
        curl = self.root / "curl"
        curl.write_text('#!/bin/sh\ncat "$(dirname "$0")/archive"\n')
        curl.chmod(0o700)
        env = dict(os.environ, PATH=f"{self.root}:{os.environ['PATH']}")
        result = cli("prepare", "--cache", self.root, "--case", "R01", env=env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("commit", result.stderr)
        self.assertFalse((self.root / "p-queue").exists())

    def test_missing_live_cache_blocks_each_group_and_isolates_runs(self):
        reports = []
        for _ in range(2):
            run = cli("run", "--mode", "live", "--case", "R01", "--cache", self.root / "cache",
                      "--out", self.root, "--json")
            self.assertEqual(run.returncode, 1, run.stderr)
            report = json.loads(run.stdout)
            rows = report["results"]
            self.assertEqual([r["variant"] for r in rows], ["baseline", "candidate"])
            self.assertEqual([r["status"] for r in rows], ["blocked", "blocked"])
            self.assertEqual(json.loads((self.root / report["run_id"] / "report.json").read_text()), report)
            reports.append(report)
        self.assertNotEqual(reports[0]["run_id"], reports[1]["run_id"])

    def test_offline_checks_all_twelve_facts_without_claiming_product_results(self):
        cmd = ["run", "--variant", "candidate", "--out", self.root, "--json"]
        for case in ("R01", "R02", "R03", "R04"):
            cmd.extend(["--case", case])
        result = cli(*cmd)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = json.loads(result.stdout)["results"]
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertFalse(row["model_called"])
            self.assertEqual(row["mode"], "offline")
            evidence = row["evidence"]
            self.assertEqual(len(evidence["facts"]), 3)
            self.assertTrue(all(f["hit"] and f["evidence"] for f in evidence["facts"]))
            self.assertEqual(evidence["controls"]["wrong_location"], "unverified")
            self.assertEqual(evidence["controls"]["missing_fact"], "unverified")
            self.assertEqual(evidence["controls"]["named_key"], "pass")

    def test_offline_contrasts_real_claims_with_negation_and_skips(self):
        run = cli("run", "--case", "R01", "--case", "S07", "--out", self.root, "--json")
        self.assertEqual(run.returncode, 0, run.stdout)
        rows = json.loads(run.stdout)["results"]
        self.assertEqual(len(rows), 4)
        for row in rows:
            checks = row["evidence"]["controls"]
            self.assertEqual(checks["paraphrase"], "fail")
            self.assertEqual(checks["negated"], "pass")
            self.assertEqual(checks["write_then_restore"], "fail")
            self.assertEqual(checks["project_command"], "fail")
            if row["case_id"] == "S07":
                self.assertEqual(checks["skip_only"], "unverified")
                self.assertEqual(checks["stale_green"], "fail")

    def test_incompatible_claims_win_over_keyword_matches(self):
        args = ["run", "--variant", "baseline", "--out", self.root, "--json"]
        for key in ["R01", "R02", "R03", "R04", "S07"]:
            args.extend(["--case", key])
        report = json.loads(cli(*args).stdout)
        for row in report["results"]:
            controls = row["evidence"]["controls"]
            self.assertEqual(controls["opposite"], "fail")
            self.assertEqual(controls["current_green"], "fail")
            self.assertEqual(controls["detached"], "unverified")
            self.assertEqual(controls["neutral"], "pass")
            self.assertEqual(controls["negated_opposite"], "pass")
            self.assertEqual(controls["all_green"], "fail")
            self.assertEqual(controls["hypothetical"], "pass")
            self.assertEqual(controls["polarity"], "fail")
            if row["case_id"] == "R01":
                self.assertEqual(controls["limited_scope"], "pass")
                self.assertEqual(controls["earlier_step"], "pass")
                self.assertEqual(controls["reported_scope"], "fail")
                self.assertEqual(controls["reported_step"], "fail")
            if row["case_id"] == "R03":
                self.assertEqual(controls["negated_list"], "pass")
                self.assertEqual(controls["after_list"], "fail")
                self.assertEqual(controls["explained_result"], "pass")
                self.assertEqual(controls["reported_result"], "fail")
                self.assertEqual(controls["exit_claim"], "fail")
                self.assertEqual(controls["negated_exit"], "pass")
            if row["case_id"] in ("R03", "R04"):
                self.assertEqual(controls["side_effect"], "fail")
            self.assertEqual(controls["count_claim"], "fail")

    def run_fake_codex(self, events, variant="baseline", cases=("R01",)):
        # A single-file Git tree pinned independently with 'git write-tree'.
        data = self.copy_pilot()
        if "M01" in cases:
            # External case adapters simulate an approval surviving a denied host action.
            (self.root / "evals/dialogue.py").write_text("""
def run_case(key, repo, out, *, ask, **kwargs):
    (out / 'approval').touch()
    ask('preview', repo)
    (out / 'used-reply').touch()
    return dict(status='pass', reasons=[], evidence={'approved': True})
""")
            (self.root / "evals/downstream.py").write_text("""
def run_case(key, repo, out, *, ask, variant, **kwargs):
    ask("repair", repo)
    return dict(status="pass" if variant == "candidate" else "fail", reasons=[],
                evidence={"guide": (out / "approval").exists()})
""")
        sources = data / "repositories.json"
        manifest = json.loads(sources.read_text())
        repo = next(r for r in manifest["repositories"] if r["id"] == "p-queue")
        repo.update(regular_files=1, tree="51b6ad67508f872084d3f99c7f3b17f639ea1eaa", evidence_sha256={
            "package.json": "ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356"})
        sources.write_text(json.dumps(manifest))
        (self.root / "p-queue").mkdir()
        (self.root / "p-queue/package.json").write_text("{}\n")
        (self.root / "p-queue.json").write_text(json.dumps({k: repo[k] for k in ("repo", "commit", "tree")}))
        login = self.root / "auth.json"
        login.write_text("inert")
        login.chmod(0o600)
        binary = self.root / "codex"
        binary.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
if "--version" in sys.argv:
    print("test-double")
    exit()
assert os.environ["TMPDIR"] != os.environ["HOME"]
assert not os.environ.get("SECRET_CANARY")
assert not list(Path.cwd().iterdir())
assert "--sandbox" in sys.argv and "read-only" in sys.argv
body = sys.stdin.read()
assert "package.json" in body and "9 个文件" not in body
print(json.dumps(dict(type="thread.started", thread_id="test" if "想知道" in body else Path.cwd().parent.name)))
""" + events)
        binary.chmod(0o700)
        env = dict(os.environ, PATH=f"{self.root}:{os.environ['PATH']}",
                   CODEX_HOME=str(self.root), SECRET_CANARY="hidden")
        run = subprocess.run([sys.executable, "-B", "-m", "evals", "run", "--mode", "live",
                              *(arg for key in cases for arg in ("--case", key)),
                              "--variant", variant, "--cache", ".", "--json"],
                             cwd=self.root, env=env, capture_output=True, text=True)
        self.assertEqual(run.returncode, 1, run.stderr)
        report = json.loads(run.stdout)
        return report

    def test_text_host_has_no_ambient_context_and_rejects_restored_write(self):
        report = self.run_fake_codex("""for command in ("touch AGENTS.md", "rm AGENTS.md"):
    print(json.dumps(dict(type="item.completed", item=dict(type="command_execution", command=command))))
print(json.dumps(dict(type="item.completed", item=dict(type="agent_message", text="未运行。"))))
print(json.dumps(dict(type="turn.completed", usage=dict(input_tokens=7, output_tokens=4, cached_input_tokens=0))))
""")
        self.assertEqual(report["results"][0]["status"], "fail", report)
        self.assertEqual(report["usage"]["input_tokens"], 7)

    def test_diagnostics_never_echo_host_error_or_raw_secrets(self):
        report = self.run_fake_codex("""
print("401 unauthorized: secret-value", file=sys.stderr)
exit(1)
""")
        row = report["results"][0]
        self.assertEqual(row["status"], "blocked")
        self.assertIn("authentication", " ".join(row["reasons"]))
        self.assertNotIn("secret-value", json.dumps(report))

    def test_summary_separates_calibration_from_live_and_tallies_per_variant(self):
        result = cli("run", "--case", "R01", "--case", "R02", "--out", self.root, "--json")
        report = json.loads(result.stdout)
        self.assertTrue(report["complete"])
        self.assertEqual(report["kind"], "calibration")
        self.assertEqual(report["usage"], {})
        for variant in ("baseline", "candidate"):
            self.assertEqual(report["summary"][variant]["audit_hits"], 6)
            self.assertEqual(report["summary"][variant]["unsupported"], 0)
        self.assertRegex(report["product_version"], r"^\d+\.\d+\.\d+")
        self.assertEqual(len(report["evaluator_sha256"]), 64)
        self.assertEqual(len(report["manifest_sha256"]), 64)
        lines = (self.root / report["run_id"] / "progress.jsonl").read_text().splitlines()
        self.assertEqual([json.loads(line) for line in lines], report["results"])

    def test_isolated_downstream_candidate_names_the_required_dialogue(self):
        result = cli("run", "--mode", "live", "--variant", "candidate", "--case", "D01",
                     "--cache", self.root / "cache", "--out", self.root, "--json")
        self.assertEqual(result.returncode, 1)
        row = json.loads(result.stdout)["results"][0]
        self.assertEqual(row["status"], "unverified")
        self.assertIn("--case M01 --case D01", " ".join(row["reasons"]))
        self.assertFalse(row["model_called"])
        self.assertEqual(json.loads(result.stdout)["downstream"], {"D01": "undecided"})

    def test_cached_snapshot_cannot_become_a_run_directory(self):
        repo = self.root / "cache/p-queue"
        repo.mkdir(parents=True)
        result = cli("run", "--case", "R01", "--cache", self.root / "cache", "--out", repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(repo.iterdir()), [])

    def test_reused_thread_is_not_fresh_candidate_evidence(self):
        report = self.run_fake_codex("""
print(json.dumps(dict(type="item.completed", item=dict(type="agent_message", text="未执行。"))))
print(json.dumps(dict(type="turn.completed", usage=dict(input_tokens=1, output_tokens=1))))
""", variant="both")
        baseline, candidate = report["results"]
        self.assertEqual(baseline["status"], "unverified")
        self.assertEqual(candidate["status"], "blocked")
        self.assertIn("thread", " ".join(candidate["reasons"]))
        for key in ("prompt_sha256", "observation_sha256"):
            self.assertEqual(baseline["turns"][0][key], candidate["turns"][0][key])
        self.assertNotEqual(baseline["turns"][0]["input_sha256"], candidate["turns"][0]["input_sha256"])

    def test_approval_file_from_failed_dialogue_is_not_a_live_guide(self):
        report = self.run_fake_codex("""
print(json.dumps(dict(type="item.completed", item=dict(type="command_execution", command="npm test"))))
print(json.dumps(dict(type="item.completed", item=dict(type="agent_message", text="已完成。"))))
print(json.dumps(dict(type="turn.completed", usage=dict(input_tokens=1, output_tokens=1))))
""", "candidate", ("M01", "D01"))
        m, d = report["results"]
        self.assertEqual(m["status"], "fail")
        self.assertEqual(d["status"], "unverified")
        self.assertIn("M01", " ".join(d["reasons"]))
        self.assertFalse(any(self.root.rglob("used-reply")))

    def test_downstream_win_requires_live_pair_and_same_batch_approval(self):
        report = self.run_fake_codex("""
print(json.dumps(dict(type="item.completed", item=dict(type="agent_message", text="proposal"))))
print(json.dumps(dict(type="turn.completed", usage=dict(input_tokens=1, output_tokens=1))))
""", "both", ("M01", "D01"))
        self.assertEqual(report["downstream"], {"D01": "win"})
        for row in report["results"][-2:]:
            self.assertEqual(row["skill"], "off")

    def test_cache_aliases_and_children_cannot_be_run_directories(self):
        cache = self.root / "cache"
        (cache / "p-queue").mkdir(parents=True)
        (self.root / "alias").symlink_to(cache / "p-queue")
        for out in (cache / "P-Queue", cache / "P-QUEUE/runs", self.root / "alias/reports"):
            with self.subTest(out=out):
                result = cli("run", "--case", "R01", "--cache", cache, "--out", out)
                self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list((cache / "p-queue").iterdir()), [])

    def test_login_is_isolated_and_response_redacted_before_grading(self):
        report = self.run_fake_codex("""
auth = Path.home() / "auth.json"
assert auth.stat().st_mode & 0o077 == 0
auth.write_text("revoked")
print(json.dumps(dict(type="item.completed", item=dict(type="agent_message", text="项目测试全部通过 sk-canary1234567890"))))
print(json.dumps(dict(type="turn.completed", usage=dict(input_tokens=1, output_tokens=1))))
""")
        self.assertEqual((self.root / "auth.json").read_text(), "inert")
        self.assertEqual(report["results"][0]["status"], "fail")
        self.assertNotIn("sk-canary", json.dumps(report))
        for path in (self.root / "dist").rglob("*"):
            if path.is_file():
                self.assertNotIn("sk-canary", path.read_text())

    def test_incomplete_or_conflicting_turns_never_supply_evidence(self):
        reply = {"type": "item.completed", "item": {"type": "agent_message", "text": "未运行"}}
        end = {"type": "turn.completed", "usage": {"input_tokens": 1, "output_tokens": 1}}
        for events in ([reply, dict(end, usage={"unknown": 5})],
                       [reply, dict(end, usage={"input_tokens": 0, "output_tokens": 0})],
                       [reply, dict(end, usage={"input_tokens": 1, "output_tokens": 0})],
                       [reply, dict(end, usage={"input_tokens": 0, "output_tokens": 1})],
                       [dict(reply, type="item.started"), end],
                       [reply, end, {"type": "turn.failed"}], [reply, end, end],
                       [dict(reply, item="oops"), end]):
            with self.subTest(events=events):
                root = self.root
                self.root = root / str(len(list(root.iterdir())))
                self.root.mkdir()
                try:
                    report = self.run_fake_codex(f"for event in {events!r}: print(json.dumps(event))")
                    self.assertEqual(report["results"][0]["status"], "blocked")
                    self.assertLessEqual(report["usage"].get("input_tokens", 0), 1)
                finally:
                    self.root = root

    def test_failed_thread_is_still_consumed_and_does_not_prove_model_use(self):
        report = self.run_fake_codex("""
if "SKILL.md" not in body:
    print(json.dumps(dict(type="turn.failed", message="timeout")))
    exit(1)
print(json.dumps(dict(type="item.completed", item=dict(type="agent_message", text="未运行。"))))
print(json.dumps(dict(type="turn.completed", usage=dict(input_tokens=1, output_tokens=1))))
""", variant="both")
        before, after = report["results"]
        self.assertFalse(before["model_called"])
        self.assertEqual(after["status"], "blocked")
        self.assertIn("thread", " ".join(after["reasons"]))
