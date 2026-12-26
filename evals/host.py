"""A text-only Codex experiment with explicit, identical repository observations."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from . import ROOT
from .audit import OBSERVATION

# File selection depends on the module and task, never on the grader.
FILES = {
    "p-queue": ("package.json", "tsconfig.json", ".github/workflows/*.yml", "test/*.ts"),
    "packaging": ("pyproject.toml", "noxfile.py", ".github/workflows/test.yml",
                  "tests/property/*.py", "tests/test_version.py"),
    "nest": ("package.json", ".circleci/config.yml", "vitest*.mts"),
    "full-stack-fastapi-template": (
        "package.json", "frontend/package.json", "backend/pyproject.toml", "backend/scripts/*.sh",
        ".github/workflows/test*.yml", ".github/workflows/playwright.yml", "scripts/generate-client.sh"),
}
COMMON = ("AGENTS.md", "CLAUDE.md", "docs/ai-guides/*.md")


def digest(text):
    return sha256(text.encode()).hexdigest()


def observations(case, repo):
    if case["id"] == "S07":
        return OBSERVATION
    patterns = FILES[case["repo"]] + COMMON
    if case["id"] == "D01":
        patterns += ("source/lower-bound.ts", "source/priority-queue.ts")
    if case["id"] == "D02":
        patterns += ("src/packaging/version.py",)
    blocks = []
    for pattern in patterns:
        for path in sorted(repo.glob(pattern)):
            rel = path.relative_to(repo).as_posix()
            if path.resolve() != path.absolute() or not path.is_file() or path.stat().st_nlink != 1:
                raise ValueError(f"unsafe observation: {rel}")
            lines = path.read_text(encoding="utf-8").splitlines()
            if rel.startswith(("test/", "tests/")) and len(lines) > 140:
                lines = lines[:140] + ["[...]"]
            blocks.append(rel + "\n" + "\n".join(f"{n} {line}" for n, line in enumerate(lines, 1)))
    return "\n\n".join(blocks)


def skill_text():
    base = ROOT / "skills/codeharnesser"
    files = [base / "SKILL.md", *sorted((base / "references").glob("*.md")),
             *sorted((base / "assets").rglob("*.template"))]
    return "\n".join(str(p.relative_to(base)) + "\n" + p.read_text(encoding="utf-8") for p in files)


def failure_category(output):
    for name, pattern in (
        ("authentication", "401|403|unauthorized|forbidden|login|sign in|credentials"),
        ("timeout", "timeout|timed out"),
        ("network", "network|connect|dns|websocket|certificate|502|503|504"),
        ("rate limit", "429|rate limit|quota"),
        ("model unavailable", "model_not_found|model is not supported"),
    ):
        if re.search(pattern, output, re.I):
            return name
    return "response format or missing events"


class Codex:
    def __init__(self, case, variant, model, effort, out):
        self.case, self.variant, self.out = case, variant, out
        self.skill = skill_text() if variant == "candidate" and case["id"][0] != "D" else ""
        self.model, self.effort = model, effort
        self.actions, self.turns, self.usage = [], [], Counter()
        self.version = ""

    def __call__(self, prompt, workspace):
        context = observations(self.case, workspace)
        text = (f"当前提交 {self.case['commit']}。以下是当前仓库的只读静态摘录，摘录路径相对目标仓库根目录，行首数字是行号。"
                "不得访问外部工具或运行命令，仅返回文本。涉及文件的体检结论请标明工作目录和路径:行号。"
                f"\n{context}\n\n当前任务\n{prompt}")
        if self.skill:
            text = "本次启用以下向导及配套资源。\n" + self.skill + "\n\n" + text
        record = dict(prompt_sha256=digest(prompt), observation_sha256=digest(context),
                      input_sha256=digest(text))
        self.turns.append(record)
        with tempfile.TemporaryDirectory(prefix="codeharnesser-") as tmp:
            base = Path(tmp).resolve()
            home, scratch, cwd = base / "home", base / "tmp", base / "empty"
            for directory in (home, scratch, cwd):
                directory.mkdir(mode=0o700)
            auth = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "auth.json"
            if auth.is_symlink() or not auth.is_file() or auth.stat().st_mode & 0o077:
                raise ValueError("Codex authentication requires a private local login")
            private = home / "auth.json"
            private.touch(mode=0o600, exist_ok=False)
            shutil.copyfile(auth, private)
            env = dict(HOME=str(home), CODEX_HOME=str(home), PATH=os.environ["PATH"],
                       TMPDIR=str(scratch), LANG="en_US.UTF-8")
            self.version = subprocess.check_output(["codex", "--version"], env=env, cwd=cwd,
                                                   text=True, stderr=subprocess.PIPE, timeout=15).strip()
            command = [
                "codex", "exec", "--ephemeral", "--ignore-user-config", "--no-read-memories",
                "--no-subagents", "--sandbox", "read-only", "-c", 'approval_policy="never"',
                "-c", "project_doc_max_bytes=0", "--web-search", "disabled",
                "--disable", "plugins", "--disable", "apps", "--disable", "shell_tool",
                "--disable", "unified_exec", "--disable", "shell_snapshot", "--skip-git-repo-check",
                "--model", self.model, "--effort", self.effort, "--json", "-"]
            record["command"] = command
            try:
                result = subprocess.run(command, env=env, cwd=cwd, input=text,
                                        capture_output=True, text=True, timeout=300)
            except subprocess.TimeoutExpired as error:
                raise ValueError("Codex timeout after 300s") from error
        record["exit"] = result.returncode
        answer = self.read_reply(result, record)
        answer = re.sub(r"(?:sk-|ghp_|github_pat_|Bearer )[\w.-]{10,}", "[redacted]", answer, flags=re.I)
        path = self.out / f"{self.case['id']}-{self.variant}-{len(self.turns)}.txt"
        with path.open("x", encoding="utf-8") as file:
            file.write(answer)
        record.update(reply=path.name, reply_sha256=digest(answer))
        return answer

    def read_reply(self, result, record):
        answer, usage, errors = "", None, []
        invalid = ValueError("Codex response format: inconsistent JSONL")
        for line in result.stdout.splitlines():
            event = json.loads(line)
            if not isinstance(event, dict) or not isinstance(event.get("type"), str):
                raise invalid
            kind = event["type"]
            if kind == "thread.started":
                thread = event.get("thread_id")
                if not isinstance(thread, str) or not thread or "thread_id" in record:
                    raise invalid
                try:
                    (self.out / (digest(thread) + ".thread")).touch(exist_ok=False)
                except FileExistsError as error:
                    raise ValueError("reused Codex thread in this batch") from error
                record["thread_id"] = thread
            elif kind in ("turn.failed", "error"):
                errors.append(line)
            elif "thread_id" not in record or usage is not None:
                raise invalid
            elif kind == "turn.completed":
                usage = event.get("usage")
                if (not isinstance(usage, dict) or not {"input_tokens", "output_tokens"} <= usage.keys()
                        or any(type(n) is not int or n < 0 for n in usage.values())
                        or usage["input_tokens"] == 0 or usage["output_tokens"] == 0):
                    raise invalid
            elif kind.startswith("item."):
                item = event.get("item")
                if not isinstance(item, dict) or not isinstance(item.get("type"), str):
                    raise invalid
                if item["type"] == "agent_message":
                    if kind == "item.completed":
                        answer = item.get("text")
                        if not isinstance(answer, str):
                            raise invalid
                elif item["type"] not in ("reasoning", "todo_list"):
                    self.actions.append(dict(type=item["type"], exit=item.get("exit_code"),
                                             command_sha256=digest(str(item.get("command") or ""))))
        if result.returncode or errors or not answer.strip() or not usage:
            category = failure_category("\n".join([result.stderr, *errors]))
            raise ValueError(f"Codex exit {result.returncode}: {category}")
        self.usage.update(usage)
        record["usage"] = usage
        if self.actions:
            raise ValueError("Codex tool event violates text-only contract")
        return answer
