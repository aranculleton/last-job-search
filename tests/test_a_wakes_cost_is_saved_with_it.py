"""The wake's cost is written before the save starts, so the save takes it.

A person's copy, 2026-12: `app.py view --end` started the background save and only then wrote
documents/helper_usage.json, so every wake ended with a file left uncommitted, and the cloud's
check at the end of the turn held the turn for it: a turn spent for nothing, each wake.
"""
from __future__ import annotations

import datetime as dt
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import app  # noqa: E402
import helper_usage  # noqa: E402
import land  # noqa: E402
import person  # noqa: E402


def test_the_wakes_cost_is_on_disk_before_the_save_starts(tmp_path, monkeypatch):
    monkeypatch.setenv(person.STATE_ENV, str(tmp_path))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "no-claude"))
    seen = []
    monkeypatch.setattr(land, "git_dir", lambda root: str(tmp_path / ".git"))
    monkeypatch.setattr(land, "_the_app", lambda root: False)

    def detach(root, message=""):
        seen.append(os.path.isfile(helper_usage.path()))
        return 0
    monkeypatch.setattr(land, "detach", detach)
    now = dt.datetime(2026, 12, 1, 9, 0, tzinfo=dt.timezone.utc)
    assert app.end_of_batch("session_EXAMPLE", "Answer the page", now) == []
    assert seen == [True]
