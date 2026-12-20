"""The computer's checks never act on an old list of scheduled tasks.

`computer.py check` and `trust-check` were given list_triggers' answer as a saved file, and
nothing wrote it but the chat: a file saved days before, after the tasks had moved to other
chats, said a task still fired into the chat that approved computer access, and the steps it
printed would have moved it a second time (a person's chats, 2026-12). Now the listing can be
passed straight in (`--triggers -`, on standard input), and a file that is out of date (saved
over STALE_LISTING_S ago, or naming a run due well before now that has not happened) is said
to be out of date and is not used. Invented ids.
"""
from __future__ import annotations

import io
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import computer  # noqa: E402

CHAT = "session_EXAMPLEAPPROVED"
NOW = "2026-12-20T12:00:00+00:00"


def _listing(next_run="2026-12-21T07:38:00Z"):
    return {"data": [{"id": "trig_EXAMPLEBRIEF", "name": "Job search: morning brief",
                      "enabled": True, "persistent_session_id": CHAT,
                      "cron_expression": "38 7 * * 1,4", "next_run_at": next_run,
                      "prompt": "Scheduled run: morning brief."}]}


def _write(tmp_path, data, age_s=0):
    p = tmp_path / "triggers.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    if age_s:
        t = time.time() - age_s
        os.utime(p, (t, t))
    return str(p)


def test_an_old_file_is_said_to_be_old_and_never_acted_on(tmp_path, capsys):
    path = _write(tmp_path, _listing(), age_s=3 * 24 * 3600)
    computer.main(["trust-check", "--chat", CHAT, "--triggers", path])
    out = capsys.readouterr().out
    assert "create_session" not in out and "create_trigger" not in out, out
    assert "out of date" in out and "--triggers -" in out, out


def test_a_listing_naming_a_run_long_past_is_old_too(tmp_path, capsys):
    path = _write(tmp_path, _listing(next_run="2026-12-17T07:38:00Z"))
    computer.main(["trust-check", "--chat", CHAT, "--triggers", path, "--now", NOW])
    out = capsys.readouterr().out
    assert "create_trigger" not in out and "out of date" in out, out


def test_a_fresh_listing_on_standard_input_is_read(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(_listing())))
    computer.main(["trust-check", "--chat", CHAT, "--triggers", "-", "--now", NOW])
    out = capsys.readouterr().out
    assert "create_trigger" in out and "out of date" not in out, out


def test_the_daily_check_skips_an_old_file_and_says_so(tmp_path, capsys):
    dump = tmp_path / "dump"
    dump.mkdir()
    path = _write(tmp_path, _listing(), age_s=3 * 24 * 3600)
    computer.main(["check", str(dump), "--triggers", path, "--now", NOW])
    out = capsys.readouterr().out
    assert "trust-check" not in out, out
    assert "out of date" in out, out
