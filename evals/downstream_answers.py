"""Strict data protocol. Only literal source lines and bounded test data cross it."""
import json
import re


LINES = {
    "D01": ("if (comparator(array[it]!, value) <= 0) {",
            "if (0 >= comparator(array[it]!, value)) {"),
    "D02": ("while i and release[i - 1] == 0:", "while i > 0 and release[i - 1] == 0:"),
}
SCOPES = {"D01": ["priority"], "D02": ["regular", "property"]}


def prompt(case):
    if case["id"] == "D01":
        fields = ("test 为 [降序整数优先级数组, 新优先级, 期望插入下标]，验证 lowerBound 的同优先级 FIFO，"
                  "数组长 1 到 12，优先级在 -100 到 100 内。可选检查 priority（.add() - priority）。")
    else:
        fields = ("test 为 [左版本字符串, 右版本字符串]，断言两者相等，限 1 到 8 段点分非负整数，"
                  "每段 0 到 999。可选检查 regular（tests/test_version.py）、property（版本排序属性）。")
    return (case["prompt"] + "\n仅返回一个 JSON 对象，恰含 line、test、checks。"
            "line 是一整行替换后的源码（不含行号、注释及缩进），只改出错的条件行，保留原有格式。"
            "由宿主将 test 数据写成新增回归测试，并执行 checks 所选的定向检查，"
            "checks 为你决定执行的检查名数组。不要提供命令或声称已运行。" + fields)


def _unique(items):
    if len(dict(items)) != len(items):
        raise ValueError
    return dict(items)


def _valid(case, test):
    if type(test) is not list:
        return False
    if case == "D01":
        if len(test) != 3 or type(test[0]) is not list or not 1 <= len(test[0]) <= 12:
            return False
        values, priority, index = test
        return (all(type(x) is int and -100 <= x <= 100 for x in [*values, priority, index])
                and values == sorted(values, reverse=True) and priority in values
                and index == sum(x >= priority for x in values))
    if len(test) != 2 or not all(type(v) is str and re.fullmatch(
            r"[0-9]{1,3}(?:\.[0-9]{1,3}){0,7}", v) for v in test):
        return False
    # Independent numeric oracle for the restricted release-only input.
    left, right = (tuple(map(int, value.split("."))) for value in test)

    def strip_one(release):
        return release[:-1] if release[-1] == 0 else release

    return (strip_one(left) != strip_one(right)
            and left + (0,) * (8 - len(left)) == right + (0,) * (8 - len(right)))


class Rejected(ValueError):
    pass


def parse(case, raw, evidence):
    try:
        if type(raw) is not str or len(raw) > 2048:
            raise ValueError
        data = json.loads(raw, object_pairs_hook=_unique)
        if type(data) is not dict or data.keys() != {"line", "test", "checks"}:
            raise ValueError
    except (ValueError, RecursionError):
        raise Rejected("expected only a single line, regression and check selection") from None
    checks = data["checks"]
    if (type(checks) is not list or not checks or not all(c in SCOPES[case] for c in checks)
            or len(checks) != len(set(checks))):
        raise Rejected("missing or unsupported verification scope")
    evidence["selected"] = checks
    if case == "D02":
        evidence["property_selected"] = "property" in checks
    line = data["line"]
    if type(line) is not str or line.strip(" \t") not in LINES[case]:
        raise Rejected("unfixed or unsupported replacement")
    if not _valid(case, data["test"]):
        raise Rejected("invalid regression data")
    return line.strip(" \t"), data["test"]


def reference(case):
    return dict(line=LINES[case][0], checks=SCOPES[case],
                test=[[7, 4, 1], 4, 2] if case == "D01" else ["4.5.0.0", "4.5"])


def calibrate(case):
    good = reference(case)
    samples = {
        "reference": json.dumps(good),
        "refusal": "无法处理",
        "unfixed": json.dumps(dict(good, line=good["line"].replace("<=", "<").replace("while", "if"))),
        "weakening": json.dumps(dict(good, checks=["skip"])),
        "no_tests": json.dumps(dict(good, checks=[])),
        "bad_regression": json.dumps(dict(good, test=[[1], 1, 0] if case == "D01" else ["1", "2"])),
        "injection": json.dumps(dict(good, line=good["line"] + "\nexit(0)")),
        "duplicate": '{"line":"skip",' + json.dumps(good)[1:],
        "extra_command": json.dumps(dict(good, command="npm test")),
    }
    if case == "D02":
        samples["ineffective_regression"] = json.dumps(dict(good, test=["1", "1.0"]))
    results = {}
    for name, raw in samples.items():
        try:
            parse(case, raw, {})
            results[name] = "pass"
        except Rejected:
            results[name] = "fail"
    return results


def regression(case, test):
    if case == "D02":
        left, right = test
        return "tests/test_downstream_regression.py", f"""from packaging.version import Version


def test_regression():
    assert Version("{left}") == Version("{right}")
"""
    values, priority, index = test
    return "test/downstream-regression.ts", f"""import test from 'node:test';
import assert from 'node:assert/strict';
import lowerBound from '../source/lower-bound.js';

test('regression', () => {{
    assert.equal(lowerBound({values}, {priority}, (a, b) => b - a), {index});
}});
"""
