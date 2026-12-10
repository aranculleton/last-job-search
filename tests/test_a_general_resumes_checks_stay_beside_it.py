"""A resume for no posting keeps its checks beside it, never in a folder under applications.

verify_batch.py filed the checks of the general resume (employer "General") as if it were an
application: documents/applications/general_<role>/ held only verify.json, and the person's
own folder check failed on it in every full CI run (a person's copy, 2026-12-09). Nothing
moved it, as it had no twin. Invented role only.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import docpaths  # noqa: E402
import person  # noqa: E402
import verify_batch  # noqa: E402


def test_the_general_resumes_checks_are_kept_beside_it(tmp_path, monkeypatch):
    monkeypatch.setenv("LJS_STATE", str(tmp_path))
    entry = {"company": "General", "role": "Data Scientist", "abbr": "General", "general": True}
    verify_batch._record(entry, [], 1, None, False)
    assert os.path.isfile(person.state("documents", "cv", "general", "verify.json"))
    assert not os.path.isdir(person.state("documents", "applications"))
    # An application's own checks stay in its folder, as ever.
    verify_batch._record({"company": "Larkspur Retail", "role": "Analyst", "abbr": "LR"}, [], 1,
                         1, True)
    assert os.listdir(person.state("documents", "applications"))


def test_a_stray_left_by_an_older_version_is_moved_by_the_folder_upgrade(tmp_path, monkeypatch):
    monkeypatch.setenv("LJS_STATE", str(tmp_path))
    base = tmp_path / "documents" / "applications"
    stray = base / "general_data_scientist"
    stray.mkdir(parents=True)
    (stray / "verify.json").write_text(json.dumps({"abbr": "General", "at": "2026-11-11T22:02:00Z",
                                                   "passed": True}))
    real = base / "larkspur_retail_analyst_lr"
    real.mkdir()
    (real / "verify.json").write_text(json.dumps({"abbr": "LR"}))
    (real / "job_posting.md").write_text("# Analyst\n")
    assert docpaths.general_strays(str(base)) == [str(stray)]
    lines = docpaths.merge_twins(str(base))
    assert lines == ["general_data_scientist: the general resume's checks moved beside it"]
    assert not stray.exists() and real.exists()
    moved = tmp_path / "documents" / "cv" / "general" / "verify.json"
    assert json.loads(moved.read_text())["at"] == "2026-11-11T22:02:00Z"
    assert docpaths.general_strays(str(base)) == []
