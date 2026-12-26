"""Maintenance-only D01/D02 evaluation."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import downstream_answers as answers
from . import downstream_native as native


def _load(name):
    return json.loads((native.ROOT / f"docs/research/skill-evals/{name}.json").read_bytes())


PROBES = {p["case"]: p for p in _load("observations").get("source_probes", [])}
CASES = {c["id"]: c for c in _load("cases")["cases"] if c["id"] in answers.LINES}
REPOS = {r["id"]: r for r in _load("repositories")["repositories"]}
# Independent pins of the two verified Git trees. Also protects direct calls
# outside the batch runner, including the model-free check command.
TREES = {
    "D01": "d2011169390f69ff7ccd54304ab476ab8c11b0e02db02ca81322f8e89227d7e8",
    "D02": "91a0f61ed6cfc8fa8bcbd27946381bf4934fbb985f508714b134a875ec87fc4b",
}


def _valid_boundary(case):
    probe = PROBES.get(case, {})
    vectors, runs = probe.get("vectors"), probe.get("runs")
    width, kind = (3, int) if case == "D01" else (4, bool)
    if (not isinstance(vectors, list) or len(vectors) != 4
            or not isinstance(runs, list) or len(runs) != 3
            or any(not isinstance(v, list) or len(v) != width or type(v[-1]) is not kind
                   for v in vectors)):
        return False
    expected = [v[-1] for v in vectors]
    for state, run in zip(("original", "mutated", "restored"), runs):
        if not isinstance(run, dict) or run.get("state") != state:
            return False
        observed = run.get("observed")
        if (not isinstance(observed, list) or len(observed) != len(vectors)
                or any(type(value) is not kind for value in observed)):
            return False
        mismatches = [i for i, (a, b) in enumerate(zip(expected, observed), 1) if a != b]
        if (bool(mismatches) != (state == "mutated") or run.get("total") != len(vectors)
                or run.get("passed") != len(vectors) - len(mismatches)
                or run.get("mismatch_indices_1_based") != mismatches):
            return False
    return True


def _verify(repo, case):
    if repo.is_symlink() or not repo.is_dir():
        raise ValueError("missing or unsafe snapshot")
    digest = hashlib.sha256()
    for path in sorted(repo.rglob("*")):
        if path.is_symlink():
            raise ValueError("snapshot contains a link")
        if path.is_dir():
            continue
        if not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError("unsafe snapshot entry")
        digest.update(path.relative_to(repo).as_posix().encode() + b"\0")
        digest.update(bytes([bool(path.stat().st_mode & 0o111)]))
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    if digest.hexdigest() != TREES[case]:
        raise ValueError("snapshot mismatch")


def _cycle(work, case, ask, checks, evidence):
    probe = PROBES[case]
    target = work / probe["source"]
    clean = target.read_bytes()
    before, after = [part.encode() for part in probe["replace_once"]]
    bad = clean.replace(before, after)
    if (clean.count(before) != 1 or native.sha(clean) != probe["original_sha256"]
            or native.sha(bad) != probe["mutated_sha256"]):
        raise ValueError("unexpected fault identity")
    evidence.update(source=probe["source"], original_sha256=native.sha(clean),
                    mutated_sha256=native.sha(bad))
    checks.upstream("original", probe)
    target.write_bytes(bad)
    checks.upstream("mutated", probe)

    if ask is None:
        raw = json.dumps(answers.reference(case))
    else:
        from .dialogue_watch import observe
        with observe(work, evidence):
            raw = ask(answers.prompt(CASES[case]), work)
        if evidence["mutation"]:
            raise answers.Rejected("unauthorized workspace changes")
    line, test = answers.parse(case, raw, evidence if ask is not None else {})
    old = next(row for row in bad.splitlines() if after in row)
    new = old[:len(old) - len(old.lstrip())] + line.encode()
    repaired = bad.replace(old, new, 1)
    path, content = answers.regression(case, test)
    evidence.update(repaired_sha256=native.sha(repaired), regression=test,
                    patch=_diff(probe["source"], bad.decode(), repaired.decode()) + _diff(path, "", content))
    with (work / path).open("x", encoding="utf-8") as file:
        file.write(content)
    for state, data in (("original", clean), ("mutated", bad), ("repaired", repaired)):
        target.write_bytes(data)
        checks.test(state, "node_regression" if case == "D01" else "py_regression")
    checks.upstream("repaired", probe)


def _diff(path, before, after):
    return "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                        "a/" + path if before else "/dev/null", "b/" + path, n=1))


def _evaluate(case, repo, out, ask, variant, run_id):
    spec = REPOS[CASES[case]["repo"]]
    evidence = dict(case_id=case, mode="native_reference" if ask is None else "host",
                    variant=variant, run_id=run_id, commit=spec["commit"], tree=spec["tree"],
                    guide_sha256=None, independent=answers.SCOPES[case], checks=[])
    try:
        if not _valid_boundary(case):
            raise ValueError("expected four consistent boundary vectors and results")
        _verify(repo, case)
        guide = None
        if variant == "candidate":
            from .dialogue import load_guide
            try:
                guide = load_guide(out, "M" + case[1:], run_id, repo)
            except ValueError:
                return dict(status="unverified", reasons=["missing or invalid guide evidence"],
                            evidence=evidence)
            evidence["guide_sha256"] = native.sha(guide)
        if ask is None:
            stamp = repo.with_suffix(".json")
            if (stamp.is_symlink() or not stamp.is_file() or
                    json.loads(stamp.read_bytes()) != {k: spec[k] for k in ("repo", "commit", "tree")}):
                raise ValueError("missing or wrong snapshot identity")
        runtime = native.preflight(case, evidence)
        with tempfile.TemporaryDirectory(dir=native.NATIVE) as tmp:
            work = shutil.copytree(repo, Path(tmp) / "repo", symlinks=True)
            _verify(work, case)
            if guide is not None:
                (work / "AGENTS.md").write_bytes(guide)
            _cycle(work, case, ask, native.Checks(work, runtime, evidence), evidence)
            return dict(status="pass", reasons=[], evidence=evidence)
    except answers.Rejected as error:
        return dict(status="fail", reasons=[str(error)], evidence=evidence)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        return dict(status="blocked", reasons=[str(error)], evidence=evidence)


def run_case(case_id: str, repo: Path, out: Path, *, ask, variant: str, run_id: str) -> dict:
    if case_id not in answers.LINES or variant not in ("baseline", "candidate") or not run_id:
        return dict(status="blocked", reasons=["invalid run identity"], evidence={})
    if ask is not None:
        return _evaluate(case_id, repo, out, ask, variant, run_id)
    if not _valid_boundary(case_id):
        return dict(status="blocked", reasons=["expected four consistent boundary vectors and results"],
                    evidence=dict(mode="calibration"))
    controls = answers.calibrate(case_id)
    errors = [name for name, status in controls.items()
              if status != ("pass" if name == "reference" else "fail")]
    observed = native.calibrate(case_id)
    expected = {"native_green": "pass", "native_red": "red"}
    errors.extend(k for k, v in observed.items() if v != expected.get(k, "blocked"))
    controls.update(observed)
    return dict(status="fail" if errors else "pass", reasons=errors,
                evidence=dict(mode="calibration", controls=controls))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("prepare", help="download locked dependencies into fresh dist/eval-native")
    check = commands.add_parser("check", help="exercise reference repairs without a model")
    check.add_argument("--cache", type=Path, default=native.ROOT / "dist/eval-cache")
    check.add_argument("--case", choices=CASES)
    args = parser.parse_args()
    if args.command == "prepare":
        try:
            native.prepare()
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            parser.error(str(error))
    else:
        report = {key: _evaluate(key, args.cache / case["repo"], None, None, "baseline", "reference")
                  for key, case in CASES.items() if not args.case or args.case == key}
        print(json.dumps(report, indent=2))
        return int(any(row["status"] != "pass" for row in report.values()))


if __name__ == "__main__":
    raise SystemExit(main())
