"""The hook that keeps a read's versions runs whatever name the page's tool has.

The hook matched "ArtifactData" exactly (a plain matcher is an exact name,
code.claude.com/docs/en/hooks, "Matcher patterns"), and in a cloud chat it never ran after a
read: every chat was told its reads kept the page's versions and pinned its writes to stale
numbers, meta/tidy at 14 where the page held 28 (the maintainer's copy, 2026-12-09).
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import page_db  # noqa: E402


def test_the_settings_match_the_tool_under_a_longer_name():
    got = json.load(open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8"))
    matchers = [e["matcher"] for e in got["hooks"]["PostToolUse"]]
    # Read the way Claude Code reads it: any character beyond letters, digits, _ - , | and
    # spaces makes it an unanchored regular expression.
    for name in ("ArtifactData", "mcp__claude-artifacts__ArtifactData"):
        assert any(re.search(m, name) for m in matchers
                   if not re.fullmatch(r"[\w\-, |]*", m)), name
    assert page_db.hook_keeps_versions()


def test_the_hook_keeps_versions_for_either_name(tmp_path):
    for name in ("ArtifactData", "mcp__claude-artifacts__ArtifactData"):
        out = tmp_path / name
        (out / "meta").mkdir(parents=True)
        (out / "meta" / "tidy.json").write_text(json.dumps({"_v": 14}), encoding="utf-8")
        event = {"tool_name": name, "tool_input": {"action": "get", "out_dir": str(out)},
                 "tool_response": f'- "tidy"  107 bytes  version 28  "{out}/meta/tidy.json"'}
        assert page_db.keep_listed_event(event) == 1, name
        assert page_db.load(str(out))["meta"]["tidy"]["version"] == 28
    assert not page_db.is_page_db_tool("Bash") and not page_db.is_page_db_tool("NotArtifactDataX")
