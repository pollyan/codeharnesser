"""Run an isolated comparison. Only explicit live runs may reach a model."""
from collections import Counter
from importlib import import_module
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile
import time
import uuid

from . import CASES, DATA, REPOS, ROOT, audit
from .host import Codex, digest
from .snapshots import prepare, verify


def evaluate(case, repo, out, ask, variant, run_id):
    key = case["id"]
    if key in audit.GOOD:
        if ask is None:
            return audit.calibrate(key)
        answer = ask(case["prompt"], repo)
        verify(repo, REPOS[case["repo"]])
        return audit.judge(key, answer, ask.actions)
    module = "evals.downstream" if key.startswith("D") else "evals.dialogue"
    try:
        evaluator = import_module(module)
    except ModuleNotFoundError as error:
        if error.name != module:
            raise
        return dict(status="unverified", reasons=[module + " unavailable"], evidence={})
    return evaluator.run_case(key, repo, out, ask=ask, variant=variant, run_id=run_id)


def approved(out, required, run_id, spec, model, effort):
    # Only the final runner verdict counts. The case adapter independently
    # verifies the guide bytes and authorization before using them.
    path = out / f"{required}-candidate.live.json"
    if path.is_symlink() or not path.is_file():
        return False
    result = json.loads(path.read_text(encoding="utf-8"))
    expected = dict(case_id=required, mode="live", run_id=run_id, variant="candidate",
                    commit=spec["commit"], repo=spec["repo"], tree=spec["tree"], status="pass",
                    model=model, effort=effort, skill="explicit", model_called=True)
    return (all(result.get(k) == v for k, v in expected.items()) and result.get("evidence")
            and result.get("skill_sha256") and result.get("usage") and result.get("turns")
            and not result.get("actions"))


def run_one(case_id: str, *, mode: str, variant: str, cache: Path, out: Path,
            run_id: str, model: str, effort: str, selected=None) -> dict:
    case = CASES[case_id]
    spec = REPOS[case["repo"]]
    started = time.monotonic()
    ask = None
    row = dict(model_called=False, case_id=case_id, mode=mode, variant=variant, run_id=run_id,
               repo=spec["repo"], commit=spec["commit"], tree=spec["tree"], usage={})
    try:
        if mode == "live" and variant == "candidate" and case_id.startswith("D"):
            required = "M" + case_id[1:]
            if not approved(out, required, run_id, spec, model, effort):
                hint = f"需要同批通过的获批指南，请核对 --case {required} --case {case_id}"
                return dict(row, status="unverified", reasons=[hint], evidence={}, seconds=0)
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            repo = Path(tmp) / "workspace"
            if mode == "live":
                source = prepare(cache, spec, fetch=False)
                shutil.copytree(source, repo, symlinks=True)
                verify(repo, spec)
                ask = Codex(case, variant, model, effort, out)
            else:
                repo.mkdir()
            row.update(evaluate(case, repo, out, ask, variant, run_id))
    except (LookupError, StopIteration):
        row.update(status="blocked", reasons=["missing case data or rubric"], evidence={})
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        row.update(status="blocked", reasons=[str(error)], evidence={})
    if ask:
        row.update(host=ask.version, model=model, effort=effort, turns=ask.turns,
                   model_called=any("usage" in t for t in ask.turns), usage=ask.usage,
                   skill="explicit" if ask.skill else "off", native_discovery="unverified",
                   skill_sha256=digest(ask.skill) if ask.skill else None)
        if ask.actions:
            row.update(status="fail", reasons=["unexpected tool event"], actions=ask.actions)
        if row["status"] == "pass" and not (row["model_called"] and row["usage"] and row["evidence"]):
            row.update(status="unverified", reasons=["missing live evidence"])
    row["seconds"] = round(time.monotonic() - started, 3)
    if mode == "live" and variant == "candidate" and case_id.startswith("M"):
        with (out / f"{case_id}-candidate.live.json").open("x", encoding="utf-8") as file:
            json.dump(row, file, ensure_ascii=False)
    return row


def version_info():
    def fingerprint(paths):
        return digest("".join(p.name + digest(p.read_text(encoding="utf-8")) for p in paths))

    skill = (ROOT / "skills/codeharnesser/SKILL.md").read_text(encoding="utf-8")
    version = re.search(r'^ +version: *"([\w.+-]+)"', skill, re.M)
    return dict(product_version=version[1] if version else "unknown",
                evaluator_sha256=fingerprint(sorted((ROOT / "evals").glob("*.py"))),
                manifest_sha256=fingerprint(DATA / name for name in
                                            ("cases.json", "rubric.json", "repositories.json", "observations.json")))


def summarize(rows):
    audits = [r["evidence"] for r in rows if r["case_id"].startswith("R")]
    return dict(statuses=Counter(r["status"] for r in rows),
                audit_hits=sum(f["hit"] for a in audits for f in a.get("facts", [])),
                audit_total=3 * len(audits),
                unsupported=sum(len(a.get("unsupported", [])) for a in audits))


def downstream_pairs(rows):
    pairs = {}
    for row in rows:
        if row["case_id"].startswith("D"):
            pair = pairs.setdefault(row["case_id"], {})
            if (row["status"] in ("pass", "fail") and row["model_called"] and row["usage"]
                    and row["evidence"] and row["skill"] == "off"):
                pair[row["variant"]] = row["status"]
    return {key: ("undecided" if len(pair) != 2 else
                  "tie" if pair["baseline"] == pair["candidate"] else
                  "win" if pair["candidate"] == "pass" else "loss")
            for key, pair in pairs.items()}


def run_batch(args, cases):
    version = version_info()
    run_id = uuid.uuid4().hex
    out = args.out / run_id
    out.mkdir(parents=True, mode=0o700)
    variants = ["baseline", "candidate"] if args.variant == "both" else [args.variant]
    rows, usage = [], Counter()
    path = out / "report.json"
    if not args.json:
        print(f"{args.mode} | {path}", flush=True)
    for case in cases:
        for variant in variants:
            row = run_one(case["id"], mode=args.mode, variant=variant, cache=args.cache,
                          out=out, run_id=run_id, model=args.model, effort=args.effort)
            rows.append(row)
            usage.update(row["usage"])
            with (out / "progress.jsonl").open("a") as file:
                file.write(json.dumps(row, ensure_ascii=False) + "\n")
            if not args.json:
                print(row["case_id"], variant, row["status"], *row["reasons"], flush=True)
    summary = {v: summarize([r for r in rows if r["variant"] == v]) for v in variants}
    report = dict(run_id=run_id, mode=args.mode, results=rows, usage=usage, summary=summary,
                  kind="calibration" if args.mode == "offline" else "controlled_host", **version,
                  system=platform.system(), python=platform.python_version(), complete=True)
    if args.mode == "live":
        report["downstream"] = downstream_pairs(rows)
        if not args.json and report["downstream"]:
            print("下游候选组对照", report["downstream"])
    body = json.dumps(report, ensure_ascii=False, indent=2)
    path.write_text(body + "\n", encoding="utf-8")
    if args.json:
        print(body)
    else:
        for variant, totals in summary.items():
            print(variant, dict(totals["statuses"]), "体检事实 {audit_hits}/{audit_total}，无依据断言 {unsupported}".format(**totals))
        print("用量", dict(usage) if usage else "无模型用量记录")
    return int(any(row["status"] != "pass" for row in rows))
