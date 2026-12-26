"""Build the local CodeHarnesser ZIP from the repository root."""

from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from zipfile import ZIP_STORED, BadZipFile, ZipFile, ZipInfo


# Small, text-only package. Bound the input before parsing an existing ZIP.
MAX_ARCHIVE_BYTES = 4 * 1024 * 1024
MANIFESTS = [f".{host}-plugin/plugin.json" for host in ("codex", "claude", "cursor", "antigravity")]
SKILL_FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "references/host-bridging-guide.md",
    "references/python-recipes.md",
    "references/stage1-scanner-probes.md",
    "references/ts-node-recipes.md",
    "assets/AGENTS.md.template",
    "assets/ai-guides/architecture.md.template",
    "assets/ai-guides/coding-conventions.md.template",
    "assets/ai-guides/domain-glossary.md.template",
    "assets/ai-guides/risk-and-guardrails.md.template",
    "assets/ai-guides/verification-and-testing.md.template",
)
FILES = [
    "README.md",
    ".agents/plugins/marketplace.json",
    ".claude-plugin/marketplace.json",
    *MANIFESTS,
    *(f"skills/codeharnesser/{name}" for name in SKILL_FILES),
]


def reject_symlinks(path):
    for part in (*reversed(path.parents), path):
        if part.is_symlink():
            raise ValueError(f"Refusing symlink: {part}")


def read_source(path):
    reject_symlinks(path)
    if not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    return path.read_bytes()


def serialize(files):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as bundle:
        bundle.comment = b"CodeHarnesser local plugin"
        for name in FILES:
            entry = ZipInfo(name)  # Fixed ZIP epoch and uncompressed bytes.
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, files[name])
    return buffer.getvalue()


def check_archive(path, contents=None):
    with path.open("rb") as stream:
        raw = stream.read(MAX_ARCHIVE_BYTES + 1)
    if len(raw) > MAX_ARCHIVE_BYTES:
        raise ValueError(f"Package exceeds {MAX_ARCHIVE_BYTES} bytes: {path}")
    with ZipFile(BytesIO(raw)) as bundle:
        if bundle.namelist() != FILES:
            raise ValueError(f"Unrecognized package: {path}")
        entries = bundle.infolist()
        if any(e.compress_type != ZIP_STORED or e.file_size != e.compress_size for e in entries):
            raise ValueError(f"Expected uncompressed entries: {path}")
        if sum(e.file_size for e in entries) > len(raw):
            raise ValueError(f"Invalid entry sizes: {path}")
        files = {name: bundle.read(name) for name in FILES}
    if contents is not None and files != contents:
        raise ValueError(f"Content mismatch: {path}")
    # ZipFile tolerates unrelated leading/trailing data and some header edits.
    if raw != serialize(files):
        raise ValueError(f"Noncanonical package: {path}")


def build():
    files = {name: read_source(Path(name)) for name in FILES}
    # This project uses a single-line description and a quoted metadata.version.
    header = files["skills/codeharnesser/SKILL.md"].decode().replace("\r\n", "\n")
    match = re.match(
        r"---\nname: codeharnesser\ndescription: (.*)\n"
        r'metadata:\n  version: "([0-9]+\.[0-9]+\.[0-9]+)"\n---(?:\n|$)',
        header,
    )
    if not match:
        raise ValueError("Invalid SKILL.md frontmatter")
    description, version = match.groups()
    if not description.strip(" \t\"'") or description.lstrip().startswith("#"):
        raise ValueError("Missing description in SKILL.md")
    for name in MANIFESTS:
        if json.loads(files[name])["version"] != version:
            raise ValueError(f"{name} must match SKILL.md version {version}")
    output = Path("dist") / f"codeharnesser-{version}.zip"
    reject_symlinks(output)
    output.parent.mkdir(exist_ok=True)
    if output.exists():
        if not output.is_file() or output.stat().st_nlink != 1:
            raise ValueError(f"Expected a single regular file: {output}")
        check_archive(output)

    temp = NamedTemporaryFile(dir=output.parent, delete=False)
    staged = Path(temp.name)
    try:
        with temp:
            temp.write(serialize(files))
        check_archive(staged, files)
        staged.replace(output)
    finally:
        staged.unlink(missing_ok=True)
    return output


if __name__ == "__main__":
    try:
        print(build())
    except (OSError, ValueError, KeyError, BadZipFile) as error:
        raise SystemExit(f"Build failed: {error}")
