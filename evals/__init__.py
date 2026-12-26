"""Maintenance-only pilot evaluation. Never installed in target repositories."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs/research/skill-evals"


def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


REPOS = {r["id"]: r for r in load("repositories")["repositories"] if r["stage"] == "pilot"}
questions = load("cases")
PILOT = questions["pilot_case_ids"]
CASES = {c["id"]: dict(c, commit=REPOS[c["repo"]]["commit"])
         for c in questions["cases"] if c["id"] in PILOT}
if len(PILOT) != 10 or set(PILOT) != CASES.keys() or len(REPOS) != 4:
    raise ValueError("Incomplete pilot manifest")
