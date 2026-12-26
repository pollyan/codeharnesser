"""Use Skill-up 1.0.0 to schedule the maintenance pilot."""
import argparse
from collections import Counter
import json
from pathlib import Path
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET

from . import CASES, PILOT, REPOS
from .runner import downstream_pairs, run_one, summarize, version_info
from .snapshots import check_output

# This is the entire local engine. Only the parent knows the actual prompts,
# rubric, paths to model credentials and run options. No shell or repo imports.
ENGINE = """
import json, socket, sys
with open(sys.argv[2], encoding="utf-8") as f:
    key = json.load(f)["case_id"]
with socket.socket(socket.AF_UNIX) as client:
    client.connect(sys.argv[1])
    client.sendall(key.encode("ascii") + b"\\n")
    print(client.makefile("r").readline().strip())
"""


def suite(root, keys, name):
    directory = root / name / "evals"
    directory.mkdir(parents=True)
    for key in keys:
        case = dict(id=key, title=key, input=dict(prompt=key))
        (directory / f"{key}.yaml").write_text(json.dumps(case))
    local = dict(command=sys.executable,
                 args=["-I", "-B", "-S", "-c", ENGINE, str(root / "socket"), "${input_file}"])
    custom = dict(transport="local", response_format="text", local=local)
    defaults = dict(timeout_seconds=3600, max_turns=1,
                    expect=dict(exit_code=0, must_contain=["pilot:pass"]))
    config = dict(schema_version="v1", environment=dict(type="none"),
                  engine=dict(name="pilot", custom=custom),
                  cases=dict(files=[f"evals/{k}.yaml" for k in keys], parallelism=1,
                             defaults=defaults), report=dict(formats=["json", "junit"]))
    path = directory / "eval.yaml"
    path.write_text(json.dumps(config))
    return path


class InvalidResult(ValueError):
    """A locally generated diagnostic safe to include in the report."""


def validate_result(row, args):
    status, reasons, evidence = row["status"], row["reasons"], row["evidence"]
    if (status not in ("pass", "fail", "blocked", "unverified")
            or not isinstance(reasons, list) or not all(isinstance(r, str) for r in reasons)
            or not isinstance(evidence, dict) or type(row["seconds"]) not in (int, float)
            or row["seconds"] < 0):
        raise InvalidResult("invalid result structure")
    if status == "pass" and not evidence:
        raise InvalidResult("missing evidence")
    if row["case_id"].startswith("R"):
        facts = evidence.get("facts", [])
        if (not isinstance(facts, list) or not isinstance(evidence.get("unsupported", []), list)
                or any(not isinstance(f, dict) or type(f.get("hit")) is not bool for f in facts)
                or (status == "pass" and (len(facts) != 3 or not all(f["hit"] for f in facts)
                                          or evidence.get("unsupported")))):
            raise InvalidResult("invalid audit evidence")
    if args.mode == "offline":
        if row["model_called"] or row["usage"]:
            raise InvalidResult("unexpected offline model usage")
    elif row["model_called"] or status == "pass":
        explicit = row["variant"] == "candidate" and not row["case_id"].startswith("D")
        if (not row["model_called"] or not {"input_tokens", "output_tokens"} <= row["usage"].keys()
                or row.get("model") != args.model or row.get("effort") != args.effort
                or not row.get("host") or not isinstance(row.get("turns"), list) or not row["turns"]
                or not all(isinstance(turn, dict) for turn in row["turns"])
                or not any(turn.get("usage") for turn in row["turns"])
                or row.get("skill") != ("explicit" if explicit else "off")
                or (explicit and not row.get("skill_sha256"))):
            raise InvalidResult("missing or inconsistent live evidence")
    # Bad adapter data must fail here, before the framework sees a pass.
    json.dumps(row, allow_nan=False, ensure_ascii=False).encode("utf-8")


def dispatch(case_id, variant, args, selected, out):
    identity = dict(case_id=case_id, variant=variant, mode=args.mode, run_id=out.name)
    spec = REPOS[CASES[case_id]["repo"]]
    expected = dict(identity, repo=spec["repo"], commit=spec["commit"], tree=spec["tree"])
    fallback = dict(expected, status="blocked", model_called=None, usage={}, evidence={})
    try:
        row = run_one(**identity, cache=args.cache, out=out, model=args.model,
                      effort=args.effort, selected=selected)
    except Exception as error:
        # Never log arbitrary exception payloads.
        return dict(fallback, reasons=[f"run_one: {type(error).__name__}"])
    try:
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in expected.items()):
            raise InvalidResult("invalid result identity")
        if type(row["model_called"]) is not bool:
            raise InvalidResult("invalid model_called")
        fallback["model_called"] = row["model_called"]
        usage = row["usage"]
        if not isinstance(usage, dict) or any(
                not isinstance(k, str) or type(v) is not int or v < 0 for k, v in usage.items()):
            raise InvalidResult("invalid usage")
        json.dumps(usage, ensure_ascii=False).encode("utf-8")
        fallback["usage"] = usage
        validate_result(row, args)
        return row
    except InvalidResult as error:
        return dict(fallback, reasons=[f"run_one: {error}"])
    except KeyError as error:
        return dict(fallback, reasons=[f"run_one: missing field {error}"])
    except (TypeError, ValueError, RecursionError) as error:
        return dict(fallback, reasons=[f"invalid run_one result: {type(error).__name__}"])


def schedule(tool, root, args, jobs, out, rows):
    env = dict(HOME=str(root), TMPDIR=str(root), PATH="/usr/bin:/bin", LANG="en_US.UTF-8")
    version = subprocess.run([tool, "--version"], cwd=root, env=env, capture_output=True,
                             stdin=subprocess.DEVNULL, timeout=10)
    if version.returncode or version.stdout.strip() != b"skill-up version 1.0.0":
        raise ValueError("expected skill-up 1.0.0")
    name = f"{args.mode}-{out.name}"
    config = suite(root, jobs, name)
    keys = iter(jobs)
    selected = {case_id for case_id, _ in jobs.values()}
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(str(root / "socket"))
        server.listen()
        server.settimeout(0.1)
        cmd = [tool, "run", config, "--output-dir", out / "skill-up"]
        with subprocess.Popen(cmd, cwd=root, env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as process:
            deadline = time.monotonic() + 60
            try:
                while process.poll() is None:
                    try:
                        conn, _ = server.accept()
                    except socket.timeout:
                        if time.monotonic() > deadline:
                            raise TimeoutError("Skill-up stopped dispatching cases")
                        continue
                    with conn:
                        conn.settimeout(5)
                        key = conn.makefile("rb").readline(128).decode("ascii").strip()
                        if key != next(keys, None):
                            raise ValueError("unexpected or repeated Skill-up case")
                        row = dispatch(*jobs[key], args, selected, out)
                        rows.append(row)
                        if not args.json:
                            print(*jobs[key], row["status"], *row["reasons"], flush=True)
                        conn.sendall(f"pilot:{row['status']}\n".encode())
                        deadline = time.monotonic() + 60
            finally:
                if process.poll() is None:
                    process.kill()
    verify_reports(out / "skill-up/iteration-1", name, jobs, rows, process.returncode)


def verify_reports(native, name, jobs, rows, code):
    """Reconcile both native reports with dispatches observed by this process."""
    for file in (native / "report.json", native / "report.xml"):
        if not file.is_file() or file.resolve() != file or file.stat().st_nlink != 1:
            raise ValueError(f"missing or unsafe {file.name} (exit {code})")
    if len(rows) != len(jobs):
        raise ValueError("missing Skill-up case results")
    expected = [(key, "PASS" if row["status"] == "pass" else "FAIL", f"pilot:{row['status']}")
                for key, row in zip(jobs, rows)]
    failures = sum(s == "FAIL" for _, s, _ in expected)
    if code != int(bool(failures)):
        raise ValueError(f"Skill-up exit {code} inconsistent with {failures} failures")
    try:
        data = json.loads((native / "report.json").read_bytes())
        actual = []
        for result in data["case_results"]:
            status = result["status"]
            if (result["grading"]["status"] != status or
                    result["gates"]["passed"] is not (status == "PASS")):
                raise ValueError
            actual.append((result["case_id"], status, result["response"]))
        if data["skill_name"] != name or actual != expected:
            raise ValueError
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("invalid or inconsistent report.json") from error
    try:
        root = ET.parse(native / "report.xml").getroot()
        suite, = root.findall("testsuite")
        tests = [(t.get("name"), "FAIL" if t.find("failure") is not None else "PASS")
                 for t in suite.findall("testcase")]
        if (root.tag != "testsuites" or suite.get("name") != name
                or suite.get("errors") != "0" or suite.get("skipped") != "0"
                or suite.get("tests") != str(len(jobs))
                or suite.get("failures") != str(failures) or tests != [(k, s) for k, s, _ in expected]
                or root.findall(".//error") or root.findall(".//skipped")):
            raise ValueError
    except (ET.ParseError, LookupError, ValueError) as error:
        raise ValueError("invalid or inconsistent report.xml") from error


def main():
    parser = argparse.ArgumentParser(prog="python3 -B -m evals.skillup")
    parser.add_argument("--case", action="append", choices=PILOT)
    parser.add_argument("--variant", choices=["both", "baseline", "candidate"], default="both")
    parser.add_argument("--mode", choices=["offline", "live"], default="offline")
    parser.add_argument("--out", type=Path, default=Path("dist/eval-runs"))
    parser.add_argument("--cache", type=Path, default=Path("dist/eval-cache"))
    parser.add_argument("--model", default="gpt-6.3-astra")
    parser.add_argument("--effort", default="high")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        check_output(args.cache, args.out)
    except ValueError as error:
        parser.error(str(error))
    tool = shutil.which("skill-up")
    if not tool:
        parser.error("skill-up 1.0.0 required on PATH")

    variants = ["baseline", "candidate"] if args.variant == "both" else [args.variant]
    jobs = {f"{key}-{v}": (key, v) for key in PILOT if not args.case or key in args.case
            for v in variants}
    out = args.out.resolve() / uuid.uuid4().hex
    out.mkdir(parents=True, mode=0o700)
    version = {}
    rows, failure = [], None
    # Short socket path even with a long per-user macOS TMPDIR.
    try:
        version = version_info()
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            schedule(Path(tool).absolute(), Path(tmp).resolve(), args, jobs, out, rows)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        failure = f"Skill-up [{', '.join(jobs)}]: {error}"
        print(failure, file=sys.stderr)
    usage = Counter()
    for row in rows:
        usage.update(row["usage"])
    summary = {v: summarize([r for r in rows if r["variant"] == v]) for v in variants}
    report = dict(run_id=out.name, mode=args.mode, results=rows, usage=usage, summary=summary,
                  system=platform.system(), python=platform.python_version(),
                  complete=failure is None, error=failure, framework="skill-up 1.0.0",
                  kind="calibration" if args.mode == "offline" else "controlled_host", **version)
    if args.mode == "live":
        report["downstream"] = downstream_pairs(rows)
        if not args.json and report["downstream"]:
            print("下游候选组对照", report["downstream"])
    body = json.dumps(report, ensure_ascii=False, indent=2)
    with (out / "report.json").open("x", encoding="utf-8") as file:
        file.write(body + "\n")
    print(body if args.json else out / "report.json")
    return int(failure is not None or any(row["status"] != "pass" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
