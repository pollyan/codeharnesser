"""Check the local distribution. These tests never ship to a target repository."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "codeharnesser"
HOSTS = ("codex", "claude", "cursor", "antigravity")


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def links(path):
    return set(re.findall(r"\]\(([^)#]+)\)", path.read_text(encoding="utf-8")))


class PluginTests(unittest.TestCase):
    def test_hosts_discover_one_skill(self):
        for host in HOSTS:
            with self.subTest(host=host):
                plugin = read_json(f".{host}-plugin/plugin.json")
                self.assertEqual(plugin["name"], SKILL.name)
                self.assertNotIn("hooks", plugin)
                directory = ROOT / plugin.get("skills", "skills")
                self.assertEqual(list(directory.glob("*/SKILL.md")), [SKILL / "SKILL.md"])

    def test_marketplaces_resolve_at_package_root(self):
        for path in (".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json"):
            with self.subTest(path=path):
                (entry,) = read_json(path)["plugins"]
                self.assertEqual(entry["name"], SKILL.name)
                source = entry["source"]
                if isinstance(source, dict):
                    self.assertEqual(source["source"], "local")
                    source = source["path"]
                self.assertEqual(source, "./")

    def test_all_resources_are_reachable_from_entrypoint(self):
        entry = SKILL / "SKILL.md"
        self.assertLessEqual(len(entry.read_text(encoding="utf-8").splitlines()), 350)
        resources = {
            p.relative_to(SKILL).as_posix()
            for folder in ("references", "assets")
            for p in (SKILL / folder).rglob("*")
            if p.is_file()
        }
        self.assertEqual(links(entry), resources)

    def test_index_links_match_available_guide_templates(self):
        index = SKILL / "assets/AGENTS.md.template"
        guides = (index.parent / "ai-guides").glob("*.md.template")
        self.assertEqual(links(index), {f"docs/ai-guides/{p.stem}" for p in guides})
        self.assertLessEqual(len(index.read_text(encoding="utf-8").splitlines()), 150)


class DistributionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        # Derive the expected resources independently from the published entry point.
        self.files = {
            "README.md",
            ".agents/plugins/marketplace.json",
            ".claude-plugin/marketplace.json",
            *(f".{h}-plugin/plugin.json" for h in HOSTS),
            "skills/codeharnesser/SKILL.md",
            "skills/codeharnesser/agents/openai.yaml",
            *(f"skills/codeharnesser/{link}" for link in links(SKILL / "SKILL.md")),
        }
        for name in self.files:
            source = ROOT / name
            self.assertEqual(source.resolve(strict=True), source)
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        versions = {read_json(f".{h}-plugin/plugin.json")["version"] for h in HOSTS}
        self.assertEqual(len(versions), 1)
        self.version = versions.pop()
        self.archive = self.root / "dist" / f"codeharnesser-{self.version}.zip"

    def build(self):
        return subprocess.run(
            [sys.executable, "-B", ROOT / "scripts/build_plugin.py"],
            cwd=self.root, capture_output=True, text=True,
        )

    def test_clean_build_contains_only_installable_files(self):
        for name in (
            "AGENTS.md",
            "docs/draft.md",
            "tests/test.py",
            "scripts/helper.py",
            "skills/other/SKILL.md",
            "skills/codeharnesser/.private/notes.md",
            "skills/codeharnesser/assets/nested/junk.md.template",
            "skills/codeharnesser/references/__pycache__/data.pyc",
        ):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"private")

        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.files), 19)
        with ZipFile(self.archive) as bundle:
            self.assertCountEqual(bundle.namelist(), self.files)
            for path in self.files:
                with self.subTest(path=path):
                    self.assertEqual(bundle.read(path), (ROOT / path).read_bytes())

    def test_inconsistent_versions_fail_before_publishing(self):
        for name in (".cursor-plugin/plugin.json", "skills/codeharnesser/SKILL.md"):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes()
                path.write_bytes(original.replace(self.version.encode(), b"9.9.9"))
                result = self.build()
                path.write_bytes(original)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.archive.exists())

    def test_invalid_skill_frontmatter_prevents_publication(self):
        path = self.root / "skills/codeharnesser/SKILL.md"
        original = path.read_text(encoding="utf-8")
        for case, invalid in (
            ("opening delimiter", original[4:]),
            ("closing delimiter", original.replace("\n---\n", "\n", 1)),
            ("name", original.replace("name: codeharnesser", "name: other")),
            ("description", re.sub(r"description:.*", "description: ", original)),
            ("metadata", original.replace("metadata:", "other:")),
        ):
            with self.subTest(case=case):
                self.archive.unlink(missing_ok=True)
                path.write_text(invalid, encoding="utf-8")
                self.assertNotEqual(self.build().returncode, 0)
                self.assertFalse(self.archive.exists())

    def test_missing_or_linked_sources_never_replace_a_good_build(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        previous = self.archive.read_bytes()
        for name in ("skills/codeharnesser/references/python-recipes.md", ".agents/plugins"):
            with self.subTest(name=name):
                source = self.root / name
                moved = source.rename(source.with_suffix(".moved"))
                self.assertNotEqual(self.build().returncode, 0)
                source.symlink_to(moved, target_is_directory=moved.is_dir())
                self.assertNotEqual(self.build().returncode, 0)
                self.assertEqual(self.archive.read_bytes(), previous)
                source.unlink()
                moved.rename(source)

    def test_rebuild_updates_own_package_but_preserves_other_files(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        (self.root / "README.md").write_bytes(b"new instructions")
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        with ZipFile(self.archive) as bundle:
            self.assertEqual(bundle.read("README.md"), b"new instructions")
        with ZipFile(self.archive, "a") as bundle:
            bundle.writestr("personal.txt", "keep this")
        previous = self.archive.read_bytes()
        self.assertNotEqual(self.build().returncode, 0)
        self.assertEqual(self.archive.read_bytes(), previous)

    def test_noncanonical_packages_are_preserved_byte_for_byte(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        original = self.archive.read_bytes()
        with ZipFile(self.archive) as bundle:
            comment = bundle.comment
            files = {name: bundle.read(name) for name in bundle.namelist()}
        with ZipFile(self.archive, "w", compression=ZIP_DEFLATED) as bundle:
            bundle.comment = comment
            for name, content in files.items():
                bundle.writestr(name, content)

        for case, altered in (
            ("prefix", b"private header" + original),
            ("suffix", original + b"private footer"),
            ("local CRC", original[:14] + b"\0" * 4 + original[18:]),
            ("compressed", self.archive.read_bytes()),
        ):
            with self.subTest(case=case):
                self.archive.write_bytes(altered)
                self.assertNotEqual(self.build().returncode, 0)
                self.assertEqual(self.archive.read_bytes(), altered)

    def test_linked_output_paths_are_rejected(self):
        dist = self.archive.parent
        dist.symlink_to(self.root, target_is_directory=True)
        self.assertNotEqual(self.build().returncode, 0)
        self.assertFalse((self.root / self.archive.name).exists())
        dist.unlink()
        dist.mkdir()
        self.archive.symlink_to(self.root / "absent")
        self.assertNotEqual(self.build().returncode, 0)
        self.assertTrue(self.archive.is_symlink())

    def test_reproducible_build_has_no_wall_clock_timestamps(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        previous = self.archive.read_bytes()
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.archive.read_bytes(), previous)
        with ZipFile(self.archive) as bundle:
            for entry in bundle.infolist():
                self.assertEqual(entry.date_time, (1980, 1, 1, 0, 0, 0))
