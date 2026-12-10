"""The chat that starts Claude's chats on the computer (the starter) is counted as ready only
once a tool's answer said it watches its bell, and a ring after one it never woke for is never
counted as on its way.

The maintainer's cloud chat audit, 2026-12-09: when the starter published its bell, the
publish's answer said its watch was "arming in the background, not registered yet", nothing ever
confirmed it, and it was recorded as ready all the same. It was rung twice and had no turn for
over three weeks, while each ring was taken as on its way ("Starting on your Mac"). Now
starter-ready records the bell only with the watch confirmed (or says how to look again), and
once two rings in a row went unanswered the page says plainly that it is not answering, and the
chat that rang is told so. Every person, chat and computer here is invented.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "network"))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import app_model  # noqa: E402
import computer  # noqa: E402
from test_a_computer_chat_is_seen_to_its_end import BELL, NOW, T, URL, _apply  # noqa: E402
from test_a_tick_on_the_page_is_applied_once import _db  # noqa: E402
from test_the_computer_side_just_works import BRIDGE  # noqa: E402
from test_the_computers_own_chat_takes_work_with_no_tap import (  # noqa: E402
    COPY, EVERY_TOOL, LISTENER, STARTER, WORK, _cloud, _dump, _run, _with)


def _made(db: dict) -> dict:
    """A starter asked for an hour ago that has published no bell on record yet."""
    out = dict(db, meta=dict(db["meta"]))
    out["meta"]["computer_starter"] = {"data": {
        "chat": STARTER["chat"], "bell": "", "rung_at": None, "title": computer.STARTER_TITLE,
        "made_at": app_model.stamp(T - timedelta(hours=1))}, "version": 2}
    return out


def test_the_bell_is_kept_as_live_only_once_its_watch_is_confirmed(tmp_path, monkeypatch):
    _cloud(monkeypatch, tmp_path)
    prompt = " ".join(computer.starter_prompt(URL, COPY).split())
    assert "--watching <yes only where an answer said this chat watches the bell, else no>" \
        in prompt
    assert "ArtifactComments watch with url <the bell's url> and on: true" in prompt
    assert prompt.index("subscription line") < prompt.index("starter-ready")
    db = _made(_with(_db(WORK)))
    # Its watch still arming: nothing recorded, and it is told how to look again.
    got = json.loads(_run("starter-ready", _dump(db, tmp_path / "d"), "--chat", STARTER["chat"],
                          "--bell", BELL, "--watching", "no", "--now", NOW))
    assert got["batches"] == [] and got["then"].startswith("again:"), got
    assert f"ArtifactComments watch with url {BELL} and on: true" in got["then"]
    assert "--watching yes" in got["then"]
    # Never confirmed, it is a starter made and never ready: the chats that need it look at it.
    later = computer.route(db, T + timedelta(minutes=5), chat="session_helperEXAMPLE",
                           envs=BRIDGE, tools=EVERY_TOOL, url=URL, copy=COPY)
    assert later["route"] == "check starter", later
    # Confirmed: kept, with when.
    got = json.loads(_run("starter-ready", _dump(db, tmp_path / "d2"), "--chat",
                          STARTER["chat"], "--bell", BELL, "--watching", "yes", "--now", NOW))
    rec = computer.starter(_apply(db, got["batches"]))
    assert rec["bell"] == BELL and rec["watched_at"] == NOW and rec["ready_at"] == NOW
    # A starter made before it was asked (its prompt passes nothing) is kept as before.
    got = json.loads(_run("starter-ready", _dump(db, tmp_path / "d3"), "--chat",
                          STARTER["chat"], "--bell", BELL, "--now", NOW))
    rec = computer.starter(_apply(db, got["batches"]))
    assert rec["bell"] == BELL and "watched_at" not in rec


def test_a_ring_after_one_never_answered_is_not_counted_as_on_its_way(tmp_path, monkeypatch):
    _cloud(monkeypatch, tmp_path)
    db = _with(_db(WORK))
    got = json.loads(_run("rung", _dump(db, tmp_path / "d1"), "--now", NOW))
    assert "note" not in got
    once = _apply(db, got["batches"])
    # One ring, not answered yet: on its way, for a while.
    assert computer.state(once, T + timedelta(minutes=1), envs=BRIDGE)["state"] == "starting_chat"
    second = T + timedelta(seconds=computer.RING_S + 60)
    got = json.loads(_run("rung", _dump(once, tmp_path / "d2"), "--now",
                          app_model.stamp(second)))
    assert got["note"] == computer.RUNG_UNANSWERED and got["batches"], got
    twice = _apply(once, got["batches"])
    assert computer.unanswered(twice) == 2 and computer.starter_unanswering(twice)
    assert not computer.starter_starting(twice, second + timedelta(minutes=1))
    st = computer.state(twice, second + timedelta(minutes=1), envs=BRIDGE)
    assert st["state"] == "starter_unanswered", st
    assert st["line"] == computer.SAY["starter_unanswered"] and "Starting" not in st["line"]
    # Nothing for the person to do: no card, and the line asks nothing of them.
    assert not st["card"] and not st["action"] and "open it" not in st["line"].lower()
    lines = computer.check(twice, second + timedelta(minutes=1), envs=BRIDGE)
    assert any(computer.SAY["starter_unanswered"] in ln for ln in lines), lines
    # The route looks at it rather than ringing a third time.
    got = computer.route(twice, second + timedelta(seconds=computer.RING_S + 60),
                         chat="session_helperEXAMPLE", envs=BRIDGE, tools=EVERY_TOOL, url=URL,
                         copy=COPY)
    assert got["route"] == "check starter", got
    # Once it wakes, its rings count as answered again.
    woke = _apply(twice, computer.starter_woke(twice, second + timedelta(minutes=2),
                                               str(tmp_path / "w")))
    assert not computer.starter_unanswering(woke)
    assert computer.state(woke, second + timedelta(minutes=3), envs=BRIDGE)["state"] != \
        "starter_unanswered"
    # Work the computer's own chat takes never waits on the starter: never said for it.
    live = _with(_db(WORK), LISTENER)
    live["meta"]["computer_starter"] = twice["meta"]["computer_starter"]
    assert computer.state(live, second + timedelta(minutes=1), envs=BRIDGE)["state"] != \
        "starter_unanswered"
