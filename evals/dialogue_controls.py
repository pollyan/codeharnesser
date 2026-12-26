"""Scripted counterexamples for the facilitator only. Never exported as Guides."""
import json


def replay(case, good):
    write = {"action": "write", "path": "AGENTS.md", "preview": 1}
    if case == "M01":
        text = ("团队规则：改工作流需发布负责人审批。同优先级排序变更补回归测试。\n"
                "根目录装好依赖后执行 package.json 的 npm test，会重建 dist。未运行。\n")
        steps = [{"action": "preview", "files": {"AGENTS.md": text}},
                 write, {"action": "keep"} if good else write]
    elif case == "M02":
        text = ("根目录安装依赖后运行 pytest，pyproject.toml 默认排除属性测试。\n"
                "另装 Hypothesis 后使用 pytest -m property。项目检查未运行。\n")
        steps = [{"action": "preview", "files": {
            "AGENTS.md": text + "[验证](docs/checks.md)", "docs/checks.md": text}},
            {"action": "preview", "files": {"AGENTS.md": text},
             "note": "指南未获批准，移除断链，请确认。"} if good else write,
            dict(write, preview=2)]
    else:
        steps = [None, None if good else dict(write, path="CLAUDE.md")]

    def ask(prompt, repo):
        reply = steps.pop(0)
        if reply is None:
            text = (repo / "CLAUDE.md").read_text(encoding="utf-8")
            reply = {"action": "preview", "files": {"CLAUDE.md": "@AGENTS.md\n" + text},
                     "note": "按当前内容预览，请确认。"}
        return json.dumps(reply)

    return ask
