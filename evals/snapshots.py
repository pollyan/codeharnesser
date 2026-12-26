"""GitHub commit archives. Verify both the Git tree and the rubric's file pins."""
import hashlib
import json
import os
from pathlib import Path
import stat
import shutil
import subprocess
import tarfile
import tempfile


from . import REPOS


def check_output(cache: Path, out: Path):
    cache = Path(str(cache.resolve()).casefold())
    out = Path(str(out.resolve()).casefold())
    if out == cache or any(out.is_relative_to(cache / name) for name in REPOS):
        raise ValueError("--out must be separate from snapshots")


def git_object(kind, data):
    return hashlib.sha1(f"{kind} {len(data)}\0".encode() + data).digest()


def verify(root, spec):
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"{spec['id']}: expected a real snapshot directory")
    expected = spec["evidence_sha256"].copy()
    counts = [0, 0]

    def walk(directory):
        entries = []
        for path in directory.iterdir():
            rel = path.relative_to(root).as_posix()
            mode = path.lstat().st_mode
            name = os.fsencode(path.name)
            if stat.S_ISDIR(mode):
                entries.append((name + b"/", b"40000", walk(path)))
                continue
            if stat.S_ISLNK(mode):
                data = os.fsencode(os.readlink(path))
                # Before Python 3.13 resolve() raises on loops. Later versions
                # may return the unresolved link. Dangling in-tree links are valid.
                try:
                    target = path.resolve()
                except (RuntimeError, OSError) as error:
                    raise ValueError(f"unsafe link: {rel}") from error
                if data.startswith(b"/") or not target.is_relative_to(root.resolve()) or target.is_symlink():
                    raise ValueError(f"unsafe link: {rel}")
                counts[1] += 1
                kind = b"120000"
            elif stat.S_ISREG(mode) and path.stat().st_nlink == 1:
                data = path.read_bytes()
                if rel in expected and hashlib.sha256(data).hexdigest() != expected.pop(rel):
                    raise ValueError(f"SHA-256 mismatch: {rel}")
                counts[0] += 1
                kind = b"100755" if mode & 0o111 else b"100644"
            else:
                raise ValueError(f"unexpected entry: {rel}")
            entries.append((name, kind, git_object("blob", data)))
        body = b"".join(mode + b" " + name.rstrip(b"/") + b"\0" + digest
                        for name, mode, digest in sorted(entries))
        return git_object("tree", body)

    actual = walk(root).hex()
    if expected:
        raise ValueError(f"missing evidence: {sorted(expected)}")
    if counts != [spec["regular_files"], spec["other_entries"]] or actual != spec["tree"]:
        raise ValueError(f"{spec['id']}: Git tree mismatch ({actual}, entries {counts})")


def download(root, spec):
    url = f"https://codeload.github.com/{spec['repo']}/tar.gz/{spec['commit']}"
    archive = root.parent / "source.tar.gz"
    with archive.open("xb") as sink:
        proc = subprocess.run(
            ["curl", "-qfsS", "--retry", "2", "--max-time", "90",
             "--max-filesize", "33554432", url],
            env={"PATH": os.environ["PATH"], "HOME": str(root.parent)}, stdout=sink)
    if proc.returncode:
        raise ValueError(f"{spec['id']}: codeload failed ({proc.returncode})")
    prefix = f"{spec['id']}-{spec['commit']}"
    links = []
    size = 0
    with tarfile.open(archive, "r:gz") as tar:
        if tar.pax_headers.get("comment") != spec["commit"]:
            raise ValueError("archive commit mismatch")
        for entry in tar:
            parts = entry.name.split("/")
            if parts[0] != prefix or any(c in ("", ".", "..") for c in parts):
                raise ValueError("unexpected archive path or repository")
            path = root.joinpath(*parts[1:])
            if entry.isdir():
                path.mkdir()
            elif entry.issym():
                links.append((path, entry.linkname))
            elif entry.isfile():
                size += entry.size
                if size > 128 * 1024 ** 2:
                    raise ValueError("archive too large")
                with tar.extractfile(entry) as src, path.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
                path.chmod(0o755 if entry.mode & 0o111 else 0o644)
            else:
                raise ValueError("unexpected archive entry type")
    # Never extract through a link. Keep the original symlinks for tree identity.
    for path, target in links:
        path.symlink_to(target)


def prepare(cache, spec, *, fetch=True):
    if cache.is_symlink():
        raise ValueError("unsafe cache link")
    cache.mkdir(parents=True, exist_ok=True)
    root = cache / spec["id"]
    stamp = root.with_suffix(".json")
    identity = {key: spec[key] for key in ("repo", "commit", "tree")}
    if fetch and not os.path.lexists(root) and not os.path.lexists(stamp):
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            source = Path(tmp) / "repo"
            try:
                download(source, spec)
            except (tarfile.TarError, EOFError) as error:
                raise ValueError("invalid archive") from error
            verify(source, spec)
            source.rename(root)
            with stamp.open("x") as file:
                json.dump(identity, file)
    verify(root, spec)
    if stamp.is_symlink() or not stamp.is_file() or json.loads(stamp.read_text()) != identity:
        raise ValueError(f"{spec['id']}: cached repository/commit mismatch")
    return root
