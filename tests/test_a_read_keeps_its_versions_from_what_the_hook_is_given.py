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
