"""The hook keeps a read's versions from what the hook is really given.

A cloud chat's hook is given the read's result as data, {"db_read": {"saved": {"files":
[{"path": ..., "version": 28}]}}}, never the listing the chat reads. Read only as text, no
version was ever kept by the hook in any copy, every write was pinned to the number its last
writer stamped (meta/tidy at 14 where the page held 28), and some were refused (a probe of
the app's own hook in a cloud chat, 2026-12-09). The event below is that probe's, with the
page's address and folder changed.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import page_db  # noqa: E402


def _event(out):
    return {"hook_event_name": "PostToolUse", "tool_name": "ArtifactData",
            "tool_input": {"action": "get", "url": "https://claude.ai/artifact/EXAMPLE",
                           "collection": "meta", "doc_id": "tidy", "out_dir": str(out),
                           "__artifactDbReadTargetPin": {"dir": f"{out}/meta", "asks": []}},
            "tool_response": {"db_read": {
                "op": "get", "collection": "meta", "doc_id": "tidy", "found": True,
                "docs": [{"id": "tidy", "data": {}, "version": 28,
                          "updatedAt": "2026-12-09T08:11:10.467484Z"}],
                "saved": {"dir": f"{out}/meta", "files": [{
                    "id": "tidy", "path": f"{out}/meta/tidy.json", "bytes": 107, "version": 28,
                    "updatedAt": "2026-12-09T08:11:10.467484Z"}], "skipped": []}}},
            "cwd": "/home/user/my-search"}


def test_the_hook_keeps_the_version_from_the_reads_data(tmp_path):
    out = tmp_path / "read"
    (out / "meta").mkdir(parents=True)
    (out / "meta" / "tidy.json").write_text(json.dumps({"_v": 14, "checked": "2026-12-09"}),
                                             encoding="utf-8")
    assert page_db.keep_listed_event(_event(out)) == 1
    assert page_db.load(str(out))["meta"]["tidy"]["version"] == 28
    assert page_db.kept_by_hook(str(out))


def test_the_listing_as_text_is_still_read(tmp_path):
    out = tmp_path / "read"
    (out / "meta").mkdir(parents=True)
    (out / "meta" / "tidy.json").write_text(json.dumps({"_v": 14}), encoding="utf-8")
    event = {"tool_name": "ArtifactData", "tool_input": {"action": "get", "out_dir": str(out)},
             "tool_response": f'- "tidy"  107 bytes  version 28  "{out}/meta/tidy.json"'}
    assert page_db.keep_listed_event(event) == 1
    assert page_db.load(str(out))["meta"]["tidy"]["version"] == 28


# ------------------------------------------------------------------ the desktop app's names
#
# In the Claude desktop app a chat has the page's database as a server's four tools
# (mcp__claude-artifacts__db_get, db_list, db_query, db_write), which the settings' matcher,
# the exact name "ArtifactData", never names: on a computer no read kept its versions, and
# hook_keeps_versions still said they were kept, so the step that keeps them by hand was never
# asked for (the maintainer's computer chat, 2026-12-09). These names' results are not known
# for certain, so they are read defensively.

DESKTOP = "mcp__claude-artifacts__db_"


def _settings(tmp_path, monkeypatch, matcher):
    root = tmp_path / "copy"
    (root / ".claude").mkdir(parents=True)
    (root / "tools").mkdir()
    (root / ".claude" / "settings.json").write_text(json.dumps({"hooks": {"PostToolUse": [{
        "matcher": matcher, "hooks": [{"type": "command", "command":
                                       "sh tools/py.sh tools/learned.py hook"}]}]}}),
        encoding="utf-8")
    monkeypatch.setattr(page_db, "_HERE", str(root / "tools"))


def test_on_a_computer_the_step_is_asked_for_until_the_matcher_names_the_desktop_tools(
        tmp_path, monkeypatch):
    import place
    _settings(tmp_path, monkeypatch, "ArtifactData")            # as the app ships it
    assert page_db.hook_keeps_versions(cloud=True) is True
    assert page_db.hook_keeps_versions(cloud=False) is False
    monkeypatch.setattr(place, "in_cloud", lambda env=None: False)
    assert page_db.hook_keeps_versions() is False
    assert "app.py versions" in page_db.after_read("$D", fresh_chat=True)
    assert page_db.after_read("$D", fresh_chat=True, cloud=True) == ""
    monkeypatch.setattr(place, "in_cloud", lambda env=None: True)
    assert page_db.hook_keeps_versions() is True
    # A matcher that names both, as Claude Code reads it: exact names split on "|", or a
    # regular expression.
    both = ("ArtifactData|mcp__claude-artifacts__db_query|mcp__claude-artifacts__db_write|"
            "mcp__claude-artifacts__db_get|mcp__claude-artifacts__db_list")
    for n, matcher in enumerate((both, "ArtifactData|mcp__claude-artifacts__.*", "*")):
        _settings(tmp_path / f"m{n}", monkeypatch, matcher)
        assert page_db.hook_keeps_versions(cloud=False) is True, matcher
        assert page_db.hook_keeps_versions(cloud=True) is True, matcher
    # The desktop names alone: a cloud chat's ArtifactData is not covered.
    _settings(tmp_path / "desk", monkeypatch, "mcp__claude-artifacts__.*")
    assert page_db.hook_keeps_versions(cloud=True) is False
    assert page_db.hook_keeps_versions(cloud=False) is True
    # A name that only looks like it: "mcp__claude-artifacts" is an exact name, no tool's.
    _settings(tmp_path / "bare", monkeypatch, "mcp__claude-artifacts")
    assert page_db.hook_keeps_versions(cloud=False) is False


def test_the_desktop_tools_are_the_page_database_and_their_reads_are_kept(tmp_path):
    for t, a in (("get", "get"), ("list", "list"), ("query", "query"), ("write", "batch")):
        assert page_db.is_page_db_tool(DESKTOP + t)
        assert page_db.db_action({"tool_name": DESKTOP + t, "tool_input": {}}) == a
    for other in ("mcp__github__db_get", "mcp__claude-artifacts__publish", "db_query", ""):
        assert not page_db.is_page_db_tool(other), other
    out = tmp_path / "read"
    (out / "meta").mkdir(parents=True)
    (out / "meta" / "tidy.json").write_text(json.dumps({"_v": 14}), encoding="utf-8")
    saved = {"saved": {"files": [{"id": "tidy", "path": f"{out}/meta/tidy.json",
                                  "version": 28}]}}
    # As data, or as a server's tool gives it, JSON in a text part.
    for response in (saved, {"content": [{"type": "text", "text": json.dumps(saved)}]},
                     [{"type": "text", "text": json.dumps(saved)}]):
        (out / page_db.LISTED_MARK).unlink(missing_ok=True)
        event = {"tool_name": DESKTOP + "get", "tool_response": response,
                 "tool_input": {"collection": "meta", "doc_id": "tidy", "out_dir": str(out)}}
        assert page_db.keep_listed_event(event) == 1, response
        assert page_db.load(str(out))["meta"]["tidy"]["version"] == 28
    # Anything else it may say is read as nothing, never as a failure.
    for response in ("not json {", {"content": [{"type": "text", "text": "[1, 2"}]}, None, 7,
                     {"content": [{"type": "text", "text": "{\"saved\": 3}"}]}):
        event = {"tool_name": DESKTOP + "query", "tool_response": response,
                 "tool_input": {"out_dir": str(out)}}
        assert page_db.keep_listed_event(event) == 0, response
    # A write is never taken for a read, nor a read without a folder.
    assert page_db.keep_listed_event({"tool_name": DESKTOP + "write", "tool_response": saved,
                                      "tool_input": {"out_dir": str(out)}}) == 0
    assert page_db.keep_listed_event({"tool_name": DESKTOP + "get", "tool_response": saved,
                                      "tool_input": {}}) == 0


def test_a_desktop_write_refused_is_never_kept_as_sent(tmp_path):
    refused = {"tool_name": DESKTOP + "write", "tool_input": {"writes": [{
        "op": "update", "collection": "meta", "doc_id": "tidy",
        "file_path": str(tmp_path / "x")}]},
        "tool_response": {"isError": True, "content": [{"type": "text", "text": "refused"}]}}
    assert page_db.keep_sent_event(refused) == 0
