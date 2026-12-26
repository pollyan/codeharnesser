"""Explicit maintainer setup and isolated native checks for the two pilot faults."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from .downstream_answers import Rejected

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "dist/eval-native"
LOCKS = ROOT / "evals/native"
FILES = ("requirements.lock", "package.json", "package-lock.json")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lock_ids(directory):
    return {name: sha((directory / name).read_bytes()) for name in FILES}


def prepare():
    if NATIVE.parent.is_symlink() or os.path.lexists(NATIVE):
        raise ValueError("dist/eval-native already exists or unsafe dist directory")
    NATIVE.mkdir(parents=True, mode=0o700)
    for name in FILES:
        shutil.copyfile(LOCKS / name, NATIVE / name)
    for name in ("home", "tmp", "cache", "wheelhouse"):
        (NATIVE / name).mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(NATIVE / "home"),
               TMPDIR=str(NATIVE / "tmp"), LANG="en_US.UTF-8")

    def install(*command):
        subprocess.run(command, cwd=NATIVE, env=env, check=True, timeout=300)

    install("npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--no-update-notifier",
            "--registry=https://registry.npmjs.org", "--cache=cache")
    install(sys.executable, "-I", "-m", "venv", "venv")
    pip = ["venv/bin/python", "-I", "-m", "pip", "--isolated", "--disable-pip-version-check"]
    pinned = ["--require-hashes", "-r", "requirements.lock"]
    install(*pip, "download", "--only-binary=:all:", "-d", "wheelhouse", *pinned)
    install(*pip, "install", "--no-index", "--no-compile", "--find-links=wheelhouse", *pinned)
    install(*pip, "check")
    (NATIVE / "prepared.json").write_text(json.dumps(lock_ids(NATIVE)))


PROPERTY = ("tests/property/test_version_ordering.py::TestReleaseSegmentZeroPadding"
            "::test_trailing_zeros_are_equal")
PY_REGRESSION = "tests/test_downstream_regression.py::test_regression"
NODE_NAMES = {"priority": ".add() - priority", "node_regression": "regression"}


def outcome(name, code, log):
    """Count only completed tests. Red requires the specific native assertion."""
    if name in NODE_NAMES:
        title = NODE_NAMES[name]
        summary = re.findall(r"^# (tests|pass|fail|cancelled|skipped|todo) (\d+)$", log, re.M)
        if summary == [("tests", "1"), ("pass", str(1 - code)), ("fail", str(code)),
                       ("cancelled", "0"), ("skipped", "0"), ("todo", "0")]:
            if code == 0 and f"ok 1 - {title}" in log.splitlines():
                return "pass"
            if (code == 1 and f"not ok 1 - {title}" in log.splitlines()
                    and "code: 'ERR_ASSERTION'" in log
                    and ("test/basic.ts:123:" if name == "priority" else
                         "test/downstream-regression.ts:") in log):
                return "red"
    else:
        count = 51524 if name == "regular" else 1
        if code == 0 and re.search(rf"(?:^|\n){count} passed in [0-9.]+s\s*\Z", log):
            return "pass"
        target = PROPERTY if name == "property" else PY_REGRESSION
        if (code == 1 and name != "regular"
                and re.search(rf"^FAILED {re.escape(target)}(?: - AssertionError:.*)?$", log, re.M)
                and "E   AssertionError: assert <Version(" in log
                and re.search(r"\n1 failed in [0-9.]+s\s*\Z", log)):
            return "red"
    return "blocked"


def calibrate(case):
    if case == "D01":
        name = "priority"
        green = ("ok 1 - .add() - priority\n# tests 1\n# pass 1\n# fail 0\n"
                 "# cancelled 0\n# skipped 0\n# todo 0")
        red = ("not " + green.replace("# pass 1\n# fail 0", "# pass 0\n# fail 1")
               + "\ncode: 'ERR_ASSERTION'\ntest/basic.ts:123:9")
        skipped = green.replace("skipped 0", "skipped 1")
        empty = "# tests 0\n# pass 0\n# fail 0"
    else:
        name = "property"
        green = "1 passed in 0.22s"
        red = f"E   AssertionError: assert <Version('0')> == <Version('0.0')>\nFAILED {PROPERTY}\n1 failed in 0.11s"
        skipped = "1 skipped in 0.01s"
        empty = "no tests ran in 0.01s"
    results = dict(native_green=outcome(name, 0, green), native_red=outcome(name, 1, red),
                   missing_evidence=outcome(name, 0, ""), zero_matches=outcome(name, 0, empty),
                   skipped=outcome(name, 0, skipped),
                   wrong_failure=outcome(name, 1, red.replace("ASSERTION", "IMPORT").replace(
                       "AssertionError", "ImportError")))
    if case == "D02":
        results["partial_regular"] = outcome("regular", 0, green)
    return results


def preflight(case, evidence):
    locks = lock_ids(LOCKS)
    stamp = NATIVE / "prepared.json"
    if (NATIVE.parent.is_symlink() or NATIVE.is_symlink() or not stamp.is_file()
            or stamp.is_symlink() or json.loads(stamp.read_bytes()) != locks or lock_ids(NATIVE) != locks):
        raise ValueError("missing or stale dist/eval-native; use evals.downstream prepare")
    evidence["locks"] = locks
    if case == "D01":
        node = shutil.which("node")
        if not node or not (NATIVE / "node_modules/tsx/package.json").is_file():
            raise ValueError("missing node or tsx")
        return node
    return str(NATIVE / "venv/bin/python")


class Checks:
    def __init__(self, repo, runtime, evidence):
        self.repo = repo
        self.runtime = runtime
        self.evidence = evidence
        self.env = dict(PATH=str(Path(runtime).parent) + ":/usr/bin:/bin", LANG="en_US.UTF-8",
                        PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                        PYTHONHASHSEED="0", TSX_DISABLE_CACHE="1", PYTHONPATH="src")
        for var in ("HOME", "TMPDIR", "XDG_CACHE_HOME"):
            path = repo.parent / var
            path.mkdir()
            self.env[var] = str(path)
        version = self.run("version", ["--version"])
        if version.returncode:
            raise ValueError("runtime unavailable")
        evidence["runtime"] = version.stdout.strip()

    def run(self, state, args):
        return subprocess.run([self.runtime, *args], cwd=self.repo, timeout=90, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              env=dict(self.env, HYPOTHESIS_STORAGE_DIRECTORY=str(
                                  self.repo.parent / ("hyp-" + state))))

    def record(self, state, name, args, status, proc, executed, **detail):
        row = dict(state=state, name=name, exit=proc.returncode, status=status, argv=args,
                   executed=executed, output_sha256=sha(proc.stdout.encode()), **detail)
        self.evidence["checks"].append(row)
        if status == "blocked":
            reason = "invalid result or execution count"
            if args[:2] == ["-m", "pytest"] and proc.stdout.rstrip().endswith(": No module named pytest"):
                reason = "missing module pytest"
            elif "ModuleNotFoundError" in proc.stdout or "ERR_MODULE_NOT_FOUND" in proc.stdout:
                reason = "missing module in native environment"
            raise ValueError(f"{state}/{name}: {reason} (exit {proc.returncode})")
        expected = "red" if state == "mutated" and name != "regular" else "pass"
        if status != expected:
            message = f"{state}/{name}: expected {expected}, observed {status}"
            if name == "regression" or state == "repaired":
                raise Rejected(message)
            raise ValueError(message)

    def test(self, state, name):
        if name in NODE_NAMES:
            path = "basic.ts" if name == "priority" else "downstream-regression.ts"
            pattern = r"^\.add\(\) - priority$" if name == "priority" else "^regression$"
            args = ["--import=tsx/esm", "--test", "--test-reporter=tap", "--test-timeout=5000",
                    "--test-name-pattern=" + pattern, "test/" + path]
        else:
            args = ["-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=short", "--no-showlocals"]
            if name == "property":
                args += ["-p", "_hypothesis_pytestplugin", "--hypothesis-seed=42", "-m", "property", PROPERTY]
            else:
                args += ["tests/test_version.py" if name == "regular" else PY_REGRESSION]
        proc = self.run(state, args)
        status = outcome(name, proc.returncode, proc.stdout)
        count = 51524 if name == "regular" else 1
        detail = {}
        if status == "red":
            detail["assertion"] = NODE_NAMES.get(name, PROPERTY if name == "property" else PY_REGRESSION)
        self.record(state, "regression" if name.endswith("_regression") else name,
                    args, status, proc, count if status != "blocked" else None, **detail)

    def upstream(self, state, probe):
        if probe["case"] == "D01":
            self.test(state, "priority")
            script = """import lowerBound from './source/lower-bound.ts';
const rows = JSON.parse(process.argv[1]);
console.log(JSON.stringify(rows.map(([a,v]) => lowerBound(a,v,(a,b) => a===b ? 0 : b-a))));"""
            args = ["--import=tsx/esm", "--input-type=module", "-e", script]
        else:
            path = "src/packaging/version.py"
            check = self.run(state, ["-c", "from pathlib import Path; import packaging.version as v; "
                                     "print(Path(v.__file__).resolve())"])
            if check.returncode or check.stdout.strip() != str((self.repo / path).resolve()):
                raise ValueError("packaging.version imported from wrong directory")
            self.evidence.setdefault("local_import", {})[state] = path
            self.test(state, "regular")
            self.test(state, "property")
            script = """import json, sys
from packaging.version import Version
print(json.dumps([Version(a) == Version(b) if op == 'eq' else Version(a) < Version(b)
                  for a, op, b, _ in json.loads(sys.argv[1])]))"""
            args = ["-c", script]
        args.append(json.dumps(probe["vectors"]))
        proc = self.run(state, args)
        original, fault = [json.dumps(run["observed"]) for run in probe["runs"][:2]]
        observed = json.loads(proc.stdout) if not proc.returncode else None
        executed = len(observed) if isinstance(observed, list) else None
        status = "blocked"
        if executed == len(probe["vectors"]):
            status = {original: "pass", fault: "red"}.get(json.dumps(observed), "blocked")
        self.record(state, "boundary", args, status, proc, executed, observed=observed)
