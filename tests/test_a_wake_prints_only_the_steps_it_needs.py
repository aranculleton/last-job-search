"""A wake prints only the steps that are needed, and says plainly that each one is.

Helpers routinely skipped two lines of a wake (a person's chats, 2026-12): the batch labelled
"the check-in", which keeps the page answered by this chat, and a `computer.py route` step
printed for work the computer's own chat was already taking, where routing does nothing. The
check-in now says it is required, and the route step is printed only when routing would do
something, marked required. Invented ids.
"""
from __future__ import annotations

import datetime as dt
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import app  # noqa: E402
import app_listen  # noqa: E402

NOW = dt.datetime(2026, 12, 20, 12, tzinfo=dt.timezone.utc)
CHAT = "session_EXAMPLEPAGECHAT"


def _db(computer_chat_live: bool) -> dict:
    db = {"work": {"w1": {"data": {"kind": "network", "status": "queued", "to": "computer",
                                   "title": "People at an example employer"}}},
          "chats": {}, "meta": {}}
    if computer_chat_live:
        db["chats"]["session_EXAMPLECOMPUTER"] = {"data": {
            "kind": "computer", "watching": True, "seen_at": "2026-12-20T11:55:00Z"}}
    return db


def test_no_route_step_while_the_computers_chat_takes_the_work(monkeypatch):
    monkeypatch.setattr(app_listen, "chat_kind", lambda *a, **k: "cloud")
    assert app.computer_line(_db(True), CHAT, NOW, "/tmp/d") == ""


def test_a_route_step_that_is_needed_says_it_is_required(monkeypatch):
    monkeypatch.setattr(app_listen, "chat_kind", lambda *a, **k: "cloud")
    line = app.computer_line(_db(False), CHAT, NOW, "/tmp/d")
    assert "computer.py route" in line and "required" in line.lower(), line


def test_the_check_in_batch_says_it_is_required():
    assert "required" in app.SEND["listen"].lower(), app.SEND["listen"]
