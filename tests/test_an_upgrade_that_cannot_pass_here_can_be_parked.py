"""An upgrade that cannot pass here is parked until the app changes it again.

The interview method's upgrade rebuilt a prep the person's chats had rewritten by hand, and
the result failed the app's own checks (too long, answers it could not ground), so each chat
undid it, and it was offered again every morning with no way to stop it but a day's "not
now" (the maintainer's copy, 2 to 9 December 2026). Now it can be parked, and the next
version of the method brings it back by itself. Invented profile.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_versions as B  # noqa: E402


def test_parked_until_the_method_changes(tmp_path, monkeypatch):
    profile = tmp_path / "profile"
    profile.mkdir()
    (profile / B.RECORD).write_text(json.dumps({"interview": {"version": 1}}), encoding="utf-8")
    monkeypatch.setenv("LJS_STATE", str(tmp_path))
    monkeypatch.setattr(B.person, "path", lambda name: str(profile / name))
    assert B.parked("interview") == ""
    assert B.main(["park", "interview", "the hand-built prep fails the size check"]) == 0
    assert "size check" in B.parked("interview")
    kept = json.loads((profile / B.RECORD).read_text(encoding="utf-8"))["interview"]
    assert kept["version"] == 1                       # still not done: only parked
    # The app's next version of the method brings it back.
    now = B.current("interview")
    monkeypatch.setattr(B, "current", lambda name: now + 1)
    assert B.parked("interview") == ""


def test_the_upgrade_check_skips_a_parked_method(monkeypatch):
    import profile_upgrades as U
    monkeypatch.setattr(B, "behind", lambda name: [(9, "2026-12-01", True, "better")])
    monkeypatch.setattr(B, "applies", lambda name: True)
    monkeypatch.setattr(B, "parked", lambda name: "")
    check = U._method_check("interview")
    assert check()
    monkeypatch.setattr(B, "parked", lambda name: "why")
    assert check() == ""
