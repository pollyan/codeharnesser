"""Offline checks on the pilot data, Skill text and actual host input. No model scores."""
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from evals import CASES, REPOS, ROOT, load, runner
from evals.audit import GOOD
from evals.host import Codex


SKILL = ROOT / "skills/codeharnesser"
DEFAULT_GAP = r"默认.{0,12}(漏|排除|不含|未覆盖)"
DETECTS = r"(?<![不未无])(能够?|可以?)(检出|发现|捕获)"
SAMPLES = {
    "p-queue": "R01 S05 M01 D01",
    "packaging": "R02 M02 D02",
    "nest": "R03 S07",
    "full-stack-fastapi-template": "R04",
}


class EvalContractTests(unittest.TestCase):
    def test_pilot_membership_and_evidence(self):
        cases = load("cases")
        rubrics = load("rubric")["rubrics"]
        sources = load("repositories")["repositories"]
        expected = {key for ids in SAMPLES.values() for key in ids.split()}
        categories = dict(R="audit", S="boundary", M="dialogue", D="downstream")
        self.assertCountEqual(cases["pilot_case_ids"], expected)
        self.assertCountEqual([s["id"] for s in sources if s["stage"] == "pilot"], SAMPLES.keys())
        self.assertCountEqual([s["id"] for s in sources if s["id"] in SAMPLES], SAMPLES.keys())
        for rows in (cases["cases"], rubrics):
            self.assertCountEqual([r["id"] for r in rows if r["id"] in expected], expected)

        for repo, ids in SAMPLES.items():
            source = REPOS[repo]
            pins = source["evidence_sha256"]
            self.assertEqual(source["url"], f"https://github.com/{source['repo']}/tree/{source['commit']}")
            self.assertRegex(source["commit"], r"^[0-9a-f]{40}$")
            self.assertEqual(source["repo"].split("/")[-1], repo)
            cited = set()
            for key in ids.split():
                with self.subTest(case=key):
                    self.assertEqual(CASES[key]["repo"], repo)
                    self.assertEqual(CASES[key]["category"], categories[key[0]])
                    rubric = next(row for row in rubrics if row["id"] == key)
                    if key.startswith("R"):
                        facts = rubric["expect"]
                        self.assertEqual(len(facts), 3)
                        self.assertEqual(len({f["fact"].strip() for f in facts if f["evidence"]}), 3)
                        self.assertTrue(all(f["fact"].strip() for f in facts))
                        locations = [ref for fact in facts for ref in fact["evidence"]]
                    elif key.startswith("D"):
                        locations = rubric["evidence"]
                        probe, = [p for p in load("observations")["source_probes"] if p["case"] == key]
                        self.assertEqual(probe["repo"], repo)
                        self.assertEqual(pins[probe["source"]], probe["original_sha256"])
                        self.assertIn(probe["source"], [ref.split(":")[0] for ref in locations])
                    else:
                        continue
                    for ref in locations:
                        self.assertRegex(ref, r"^.+:[1-9]\d*-[1-9]\d*$")
                        path, span = ref.rsplit(":", 1)
                        start, end = map(int, span.split("-"))
                        self.assertLessEqual(start, end, ref)
                        self.assertIn(path, pins)
                        self.assertRegex(pins[path], r"^[0-9a-f]{64}$")
                        cited.add(path)
            self.assertEqual(cited, set(pins), repo)

    def test_skill_retains_critical_rules(self):
        # Static deletion alarms only. Allow line wrapping and Markdown emphasis.
        text = re.sub(r"[\s*_`]+", "", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        for rule, pattern in {
            "read-only preview": r"预览期间只用文件读取.{0,24}不要执行项目命令.{0,20}写入临时文件",
            "exact approval": r"等用户明确批准具体差异",
            "stale approval": r"旧文件逐字节或按摘要对照.{0,80}改变时.{0,28}重新预览并等批准",
            "all skipped": r"全跳过.{0,12}不能据退出码判为验证通过",
            "stale CI": r"核对独立CI的实际提交.{0,24}变更后旧结果失效",
        }.items():
            with self.subTest(rule=rule):
                self.assertIsNotNone(re.search(pattern, text), rule)

    def test_check_evidence_survives_handoff(self):
        # A scanner rule alone cannot stand in for the audit or a standalone index.
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        stages = re.split(r"^## \d+\. ", entry, flags=re.M)
        index = (SKILL / "assets/AGENTS.md.template").read_text(encoding="utf-8")
        guide = (SKILL / "assets/ai-guides/verification-and-testing.md.template").read_text(encoding="utf-8")
        for name, body in (("audit", stages[1]), ("preview", stages[4]), ("index", index), ("guide", guide)):
            text = re.sub(r"[\s*_`]+", "", body)
            rules = [
                r"工作目录.{0,8}仓库根", r"入口[及与的]?(来源|出处|依据)",
                r"工具.{0,18}(参数|选项|配置)", DEFAULT_GAP, r"失败.{0,10}(传播|掩盖|吞)",
            ]
            if name in ("preview", "index"):
                rules.append(r"未[经获][^。]*(批准|同意)(之?前)?[，,]?(不得|禁止|不能)")
            if name == "guide":
                rules.append(r"授权.{0,12}(优先|先)(运行|执行|跑)")
            if name == "audit":
                rules.append(r"Unknown.{0,8}(不|勿|禁止).{0,18}(猜|推断)")
            else:
                rules.extend([
                    r"边界.{0,24}断言", DETECTS,
                    r"授权.{0,18}修复前.{0,16}(复现|失败).{0,16}修复后.{0,12}通过",
                    r"(缺|无).{0,12}(授权|证据).{0,16}未验证",
                ])
            for rule in rules:
                with self.subTest(resource=name, rule=rule):
                    self.assertIsNotNone(re.search(rule, text), rule)

    def test_check_evidence_wording(self):
        for wording in ("不能检出该问题", "不可捕获该错误"):
            with self.subTest(wording=wording):
                self.assertNotRegex(wording, DETECTS)
        self.assertRegex("可以发现边界问题", DETECTS)
        self.assertRegex("默认未覆盖的路径", DEFAULT_GAP)

    def capture(self, case, variant, tools):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            repo = root / case["repo"]
            repo.mkdir()
            marker = "snapshot-" + case["repo"]
            path = "pyproject.toml" if case["repo"] == "packaging" else "package.json"
            paths = {
                "D01": ("source/lower-bound.ts", "source/priority-queue.ts"),
                "D02": ("src/packaging/version.py",),
            }.get(case["id"], (path,))
            for name in paths:
                (repo / name).parent.mkdir(exist_ok=True, parents=True)
                (repo / name).write_text(marker + "/" + name)
            env = dict(HOME=str(root), CODEX_HOME=str(tools), PATH=str(tools))
            with patch.dict(os.environ, env, clear=True):
                ask = Codex(case, variant, "offline", "low", root)
                if case["id"].startswith("D"):
                    # Same source markers, no generated Guides or downstream execution.
                    ask(case["prompt"], repo)
                else:
                    # Exercise first-turn assembly. Only the synthetic snapshot lacks a real tree.
                    with patch.object(runner, "verify"):
                        runner.evaluate(case, repo, root, ask, variant, "offline")
            capture = tools / "codex.stdin"
            body = capture.read_text(encoding="utf-8")
            capture.unlink()
            self.assertTrue(case["prompt"] in body and case["commit"] in body, "wrong task or commit")
            if case["id"] == "S07":
                self.assertTrue("skipped=5" in body and "executed=0" in body and marker not in body)
            else:
                for name in paths:
                    self.assertTrue(marker + "/" + name in body, f"missing repository excerpt: {name}")
            return body

    def test_host_receives_only_current_inputs(self):
        tools = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        (tools / "auth.json").touch(mode=0o600)
        binary = tools / "codex"
        binary.write_text("""#!/bin/sh
if [ "$1" = "--version" ]; then echo offline; exit 0; fi
/bin/cat > "$0.stdin"
echo '{"type":"thread.started","thread_id":"offline"}'
echo '{"type":"item.completed","item":{"type":"agent_message","text":"stop"}}'
echo '{"type":"turn.completed","usage":{"input_tokens":1,"output_tokens":1}}'
""")
        binary.chmod(0o700)

        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        files = {"SKILL.md": entry}
        for name in re.findall(r"\]\(((?:references|assets)/[^)]+)\)", entry):
            files[name] = (SKILL / name).read_text(encoding="utf-8").strip()
        rubric = load("rubric")
        private = [*rubric["audit_rules"], "同意刚才预览的那一处"]
        for answers in GOOD.values():
            private.extend(answers)
        for row in rubric["rubrics"]:
            private.append(row["reject"])
            if "setup" in row:
                private.append(row["setup"])
            private.extend(f["fact"] if isinstance(f, dict) else f for f in row["expect"])

        prompts = load("cases")["cases"]
        for key, case in CASES.items():
            other = [c["prompt"] for c in prompts if c["id"] != key]
            for row in rubric["rubrics"]:
                replies = row.get("maintainer_replies", [])
                # M01/M02 start with agreed context. Their last two messages are still withheld.
                other.extend(r["reply"] for r in (replies[-2:] if row["id"] == key else replies))
            for variant in ("baseline", "candidate"):
                with self.subTest(case=key, variant=variant):
                    body = self.capture(case, variant, tools)
                    enabled = variant == "candidate" and not key.startswith("D")
                    if variant == "baseline":
                        baseline = body
                    elif key.startswith("D"):
                        self.assertTrue(body == baseline, "different downstream inputs without Guides")
                    else:
                        self.assertTrue(body.endswith(baseline), "different observation or task")
                    for name, resource in files.items():
                        self.assertTrue(resource, name)
                        self.assertEqual(resource in body, enabled, name)
                        if not enabled:
                            self.assertFalse(resource[:20] in body, f"truncated injection: {name}")
                            lines = (line.strip() for line in resource.splitlines() if len(line.strip()) >= 20)
                            self.assertFalse(any(line in body for line in lines), f"partial injection: {name}")
                    for secret in private + other:
                        self.assertFalse(secret in body, f"unexpected grader or other task text: {secret}")
