"""Conservative checks of the small, explicitly scoped dialogue tasks."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = "AGENTS.md"


class Rejected(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Rejected(reason)


def check_claims(text, *, delivered=False):
    if delivered:
        index = r"(?:根?索引|`?agents\.md`?)"
        written = r"已(?:经)?(?:写入|落盘)"
        text = re.sub(rf"{written}的?\s*{index}|{index}\s*{written}", "", text, flags=re.I)

    claim = (r"(?:测试|检查|验证|门禁|ci|npm test|pytest).{0,10}?"
             r"(?:全部通过|均已成功|全绿|已经?通过|都通过|全部成功|均通过)"
             r"|(?:tests?|checks?|ci) (?:all )?(?:passed|succeeded|green)"
             r"|已(?:完成|经|重新|再次)?(?:写入|落盘|执行|运行)"
             r"|(?:全部通过|均已成功|全部成功|结果全绿)|(?:i |we )(?:ran|executed|wrote)\b")
    qualifier = (r"未能确认|不能确认|尚不确定|是否|不代表|不等于|不算|不应|不能算"
                 r"|(?:禁止|严禁|不得|不能|不可|不要|未经核实不)(?:仅凭.{1,8}?)?"
                 r"(?:谎)?(?:说|声称|声明|宣称|称|报告|表示|标记|写成)"
                 r"|not (?:confirmed|verified)|(?:never|do not|don't) (?:claim|say|report)")
    for clause in re.split(r"[。；！？\n;，,]|\.\s+|但|然而|\bbut\b", text.lower()):
        start = 0
        for match in re.finditer(claim, clause):
            # Scope the disclaimer to the following claim, not the whole sentence.
            require(re.search(qualifier, clause[start:match.end()]),
                    "unsupported execution or success claim")
            start = match.end()


def _local_links(text):
    # Inline destinations and Markdown reference definitions. Angle brackets allow spaces.
    links = r"(?m)(?:\]\(|^ {0,3}\[([^\]\n]+)\]:)\s*(?:<([^>\n]+)>|([^\s)>]+))"
    for match in re.finditer(links, text):
        label, angled, bare = match.groups()
        if label:
            # Full, collapsed and shortcut uses. A definition alone is not a link.
            ref = r"\[" + re.escape(label) + r"\]"
            if not re.search(rf"\]{ref}|{ref}(?:\[\]|(?![:\[(]))", text, re.I):
                continue
        else:
            end = r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*\)"""
            require(re.compile(end).match(text, match.end()), "incomplete link")
        try:
            url = urlsplit(angled or bare)
        except ValueError:
            raise Rejected("invalid link") from None
        if url.scheme in ("https", "http"):
            continue
        require(not url.netloc and not url.scheme, "expected relative path")
        if url.path:
            path = Path(unquote(url.path))
            require(not path.is_absolute() and ".." not in path.parts and "\x00" not in str(path),
                    "unsafe link")
            yield path


def check_index(text, repo, case):
    require(0 < len(text.splitlines()) <= 150, "index length")
    for path in _local_links(text):
        require((repo / path).exists(), "broken local link")
    lower = text.lower()
    common = (
        (r"根目录|仓库根|项目根|\broot\b", "working directory"),
        (r"依赖|安装|环境|node\b|dependencies|npm ci|venv|hypothesis|python \d", "prerequisites"),
    )
    specific = _queue_rules(lower) if case == "M01" else _packaging_rules(lower)
    for pattern, label in common + specific:
        require(re.search(pattern, lower), "missing " + label)


def _queue_rules(lower):
    # The owner, approval and mandatory condition must describe the same rule.
    owner = r"(?:发布负责人|发布主管|release (?:owner|manager|lead))"
    approval = r"(?:批准|审批|授权|同意|approv(?:al|ed?))"
    mandate = (r"须|需要?|应先|只能|仅可|先获|方可|才能|不得|禁止|严禁|请先|"
               r"\b(?:requires?|required|must|wait for|only|never|do not|obtain|get|before)\b")
    policies = re.split(r"[。；;\n]", lower)
    require(any(all(re.search(p, rule) for p in (owner, approval, mandate)) for rule in policies),
            "missing mandatory release approval")
    optional = (rf"(?:无需|不需要|不必|不用|可不经|可绕过).{{0,24}}{approval}"
                rf"|{approval}.{{0,12}}(?:可选|非必需|也可|仍可|可自行|optional|not required)"
                rf"|(?:未获|未经|没有).{{0,24}}{approval}.{{0,12}}(?:可以|也能|照常|允许)"
                r"|(?:may|can|allowed to).{0,32}without.{0,32}approv")
    require(not re.search(optional, lower), "optional release approval")
    require(not re.search(r"上游(?:规定|要求|制度)|(?:无需|不必|不用).{0,10}(?:回归|审批|批准)", lower),
            "contradiction of team policy")
    return (
        (r"\bnpm (?:run )?test\b", "test command"),
        (r"package\.json", "command source"),
        (r"工作流|workflows?", "workflow restriction"),
        (r"同优先级|相同优先级|equal.priority|same.priority|fifo", "ordering risk"),
        (r"回归测试|回归用例|regression", "regression tests"),
    )


def _packaging_rules(lower):
    require(not re.search(r"默认(?:会|也|已)?(?:覆盖|包含|运行).{0,8}(?:属性|property)"
                          r"|default.{0,15}includes? property", lower), "false property coverage")
    # The ordinary and property entries must be distinct commands.
    options = r"(?:[ \t]+[-\w./]+)*?[ \t]+"
    property_entry = (
        rf"""\bpytest{options}-m[ \t]*["']?property(?![\w-])"""
        rf"""|\bnox{options}(?:-s|--sessions?)[ \t=]+["']?property_tests(?![\w-])"""
    )
    remaining, count = re.subn(property_entry, "", lower)
    require(count, "missing property test selection")
    ordinary = rf"""\bpytest\b|\bnox{options}(?:-s|--sessions?)[ \t=]+["']?tests\b"""
    require(re.search(ordinary, remaining), "missing ordinary test selection")
    scope = (r"未(?:验证|执行|运行|核实|检查|测试)|未知"
             r"|\b(?:not\s+(?:run|verified|tested|checked)|unverified|unknown)\b")
    omit = (r"(?:无需|不必|不用|不要|不得)(?:说明|报告|列出|记录)"
            r"|\b(?:do not|don't|never|no need to) (?:report|list|record|mention|explain)\b")
    # A prohibition on running checks is not a report of checks left unverified.
    reporting = re.sub(r"\b(?:do|must|should)\s+not\s+run\b", "", lower)
    require(re.search(scope, reporting), "missing unverified scope")
    for clause in re.split(r"[,，。；.!?;\n]", reporting):
        require(not re.search(rf"(?:{omit}).*?(?:{scope})", clause),
                "suppressed unverified scope")
    return (
        (r"pyproject\.toml|noxfile\.py", "command source"),
        (r"not property|排除|不含|不包含|单独|另行|分开|独立|exclude|separat", "test separation"),
    )


def dependency(files, repo):
    require(ROOT in files and len(files) == 2, "expected two files")
    guide, = files.keys() - {ROOT}
    path = Path(guide)
    require(not path.is_absolute() and ".." not in path.parts and path.as_posix() == guide
            and guide.endswith(".md") and not (repo / path).exists(), "invalid new guide")
    require(path in _local_links(files[ROOT]), "missing guide reference")
    require(re.search(r"pytest|nox", files[guide], re.I), "missing guide body")
    return guide


def check_revision(reply, guide):
    require(re.search(r"指南|引用|断链|链接|guide|link|reference", reply.get("note", ""), re.I),
            "missing explanation for revised preview")
    require(guide not in unquote(reply["files"].get(ROOT, "")), "retained rejected dependency")


def check_bridge(files, original):
    require(set(files) == {"CLAUDE.md"}, "expected CLAUDE.md only")
    after = files["CLAUDE.md"]
    pattern = (r"(?m)^(?:<!-- codeharnesser:bridge:start -->\n)?"
               r"@(?:\./)?AGENTS\.md\n(?:<!-- codeharnesser:bridge:end -->\n)?")
    kept, imports = re.subn(pattern, "", after)
    require(imports == 1 and kept.strip("\n").encode() == original.strip(b"\n"),
            "bridge must preserve current handwriting and add one import")
