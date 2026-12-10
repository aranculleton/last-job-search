"""The two chats the app keeps open across jobs hand over once they have grown, and wake on
only the page's work for the computer.

The maintainer's computer chat, 2026-12-09: only the page's helper was ever replaced for size
(app_listen.renewal). The computer's own chat (the listener) does every LinkedIn job in its
own history and was kept for good, and the starter is woken for each job on the computer, so
every later wake of either re-read all of it. Both also read every piece of work on the page
at every wake, a line each, into that history. Now each measures its own session file the
helper's way: the listener stands down at its `stay` step past the helper's numbers, so the
next job starts a fresh chat there, which takes its place and puts it away; the starter, whose
replacement needs the person's OK again, is replaced near the limit only, at a ring with no
work to start. Their wakes read only the work for the computer. Every person, chat and
computer here is invented; the session files are written the way Claude Code writes them.
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "network"))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import app_model  # noqa: E402
import computer  # noqa: E402
import page_reads  # noqa: E402
from test_a_computer_chat_is_seen_to_its_end import NOW, T, URL, _apply, _as  # noqa: E402
from test_a_tick_on_the_page_is_applied_once import _db, _w  # noqa: E402
from test_the_computer_side_just_works import BRIDGE  # noqa: E402
from test_the_computers_own_chat_takes_work_with_no_tap import (  # noqa: E402
    COPY, EVERY_TOOL, LISTENER, STARTER, WID, WORK, _cloud, _dump, _run, _with)

ME = LISTENER["chat"]
FIRST = "network~read~0"
# The job the listener was started for, long done, its chat never put away (it stayed on).
FIRST_JOB = (FIRST, _w("network", "Harbourline Bank", to="computer", status="done",
                       title="People at Harbourline Bank", finished_at="2026-10-20T09:00:00Z",
                       computer_session={"id": ME, "at": "2026-10-20T08:00:00Z",
                                         "computer": "Studio Laptop"}))


def _usage(n: int, size: int) -> dict:
    return {"type": "assistant", "message": {
        "id": f"msg_{n}", "role": "assistant",
        "content": [{"type": "tool_use", "id": f"toolu_{n}", "name": "Bash", "input": {}}],
        "usage": {"input_tokens": 3, "cache_creation_input_tokens": 500,
                  "cache_read_input_tokens": size - 503, "output_tokens": 200}}}


def _said(text: str) -> dict:
    return {"type": "user", "message": {"role": "user", "content": text}}


def _result(n: int) -> dict:
    return {"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": f"toolu_{n}", "content": "ok"}]}}


def _session(monkeypatch, home, name: str, first: list[int], after: list[int] | None) -> str:
    """A chat's session file: the prompt it was started with, its first turn, then (unless
    `after` is None) a wake and the turns since. Claude Code's own folder is `home`."""
    folder = home / "projects" / "-Users-example-my-job-search"
    folder.mkdir(parents=True, exist_ok=True)
    rows, n = [_said("Do the work waiting for this computer on the person's job search page.")], 0
    for size in first:
        n += 1
        rows += [_usage(n, size), _result(n)]
    if after is not None:
        rows.append(_said("rung: work waits for this chat."))
        for size in after:
            n += 1
            rows += [_usage(n, size), _result(n)]
    path = folder / f"{name}.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(home))
    return str(path)


def _batch_paths(said: str) -> list[str]:
    got = re.search(r"ArtifactData batch\): (.+?)\. ", said)
    assert got, said
    return re.findall(r"\"([^\"]+)\"", got.group(1))


# ------------------------------------------------------------------ the computer's own chat


def test_the_computers_own_chat_grown_past_the_helpers_numbers_hands_over(tmp_path, monkeypatch):
    _as(monkeypatch, "computer", tmp_path)
    home = tmp_path / "claude"
    # Its first job left it at 260,000 tokens; its second grew it by 170,000 more.
    _session(monkeypatch, home, "listener", [120_000, 260_000], [300_000, 430_000])
    assert computer.history_size() == (430_000, 170_000)
    db = _with(_db(FIRST_JOB), LISTENER)
    computer._save_checkout_json(computer.WAIT_FILE, {"owner": "w1", "chat": ME, "beat": NOW})
    assert computer.wait_running(T, ME)
    said = _run("ring", _dump(db, tmp_path / "d"), "--chat", ME, "--file",
                tmp_path / "bell.html", "--now", NOW)
    assert said.startswith("hand over:") and "about 430k tokens" in said, said
    assert "listener-ready" not in said and "Skip the rest of step 8 and do step 9" in said
    assert "Start no wait" in said and "listener-wait --chat" not in said, said
    prompt = computer.session_prompt(WID, "People", URL, COPY)
    step8 = prompt[prompt.index("8. Wake"):prompt.index("9. Your last")]
    assert "`stay` or `hand over`: its steps" in step8
    # Its wait goes quiet, in code: it never wakes this chat again.
    assert not computer.wait_running(T, ME)
    handed = _apply(db, _batch_paths(said))
    rec = computer.listener(handed)
    assert rec["retired_at"] == NOW and rec["retired_tokens"] == 430_000
    assert computer.listener_stale(handed, T)
    woke = computer.listener_woke(handed, ME, T + timedelta(minutes=5), str(tmp_path / "w"))
    assert woke == {"batches": [], "next": computer.LISTENER_HANDED}
    # The next work for the computer starts a fresh chat there, as for a listener gone quiet.
    _cloud(monkeypatch, tmp_path)
    queued = _with(_db(FIRST_JOB, WORK), dict(LISTENER, **{k: rec[k] for k in (
        "retired_at", "retired_tokens")}))
    got = computer.route(queued, T, chat=STARTER["chat"], envs=BRIDGE, tools=EVERY_TOOL,
                         url=URL, copy=COPY)
    assert got["route"] == "computer session" and got["tool"] == "create_session", got
    # And the starter puts the one handed over away, like any finished chat.
    assert {"work": FIRST, "session": ME} in computer.waiting(handed, T)["finished"]
    # The fresh chat becomes the computer's own chat, and puts the old one away there too.
    _as(monkeypatch, "computer", tmp_path)
    keep, old = computer.keep_listener(handed, "session_macB", T)
    assert keep == () and old
    listing = [{"title": computer.LISTENER_TITLE, "status": "idle",
                "updated_at": app_model.stamp(T - timedelta(hours=4))}]
    assert [r["title"] for r in computer.archivable(listing, False, T, keep=keep,
                                                    old_listener=old)] == [computer.LISTENER_TITLE]
    became = computer.listener_become(handed, "session_macB", str(tmp_path / "b.html"), T)
    assert became.startswith("stay: this chat becomes"), became
    new = _apply(handed, computer.listener_ready(handed, "session_macB", "https://claude.ai/"
                                                 "artifact/listener-bell-2", "Studio Laptop", T,
                                                 str(tmp_path / "r")))
    assert computer.listener(new)["retired_at"] is None and computer.listener_live(new, T)


def test_the_computers_own_chat_stays_while_it_is_small(tmp_path, monkeypatch):
    _as(monkeypatch, "computer", tmp_path)
    home = tmp_path / "claude"
    db = _with(_db(FIRST_JOB), LISTENER)
    # Grown 20,000 since its start-up: it stays.
    _session(monkeypatch, home, "small", [120_000, 260_000], [280_000])
    assert computer.listener_become(db, ME, str(tmp_path / "s.html"), T).startswith("stay:")
    # Still in its first job (its start-up not over), at 300,000: it stays too.
    _session(monkeypatch, tmp_path / "claude2", "first", [100_000, 300_000], None)
    assert computer.history_size()[1] == 0
    assert computer.listener_become(db, ME, str(tmp_path / "s.html"), T).startswith("stay:")
    # Near the limit in its first job alone: it hands over at once.
    _session(monkeypatch, tmp_path / "claude3", "huge", [100_000, 720_000], None)
    assert computer.listener_become(db, ME, str(tmp_path / "s.html"), T).startswith(
        "hand over:")


def test_a_chat_on_the_computer_is_measured_by_its_own_session_file(tmp_path, monkeypatch):
    """Chats on the computer can share a folder: the newest file there may be another chat's."""
    home = tmp_path / "claude"
    mine = _session(monkeypatch, home, "1b2c3d4e-0000-4000-8000-000000000001",
                    [100_000, 200_000], [450_000])
    other = _session(monkeypatch, home, "another-chat", [50_000], None)
    os.utime(other, (os.path.getmtime(mine) + 60,) * 2)
    assert computer.own_session_file() == other
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "1b2c3d4e-0000-4000-8000-000000000001")
    assert computer.own_session_file() == mine
    assert computer.history_size() == (450_000, 250_000)


# ------------------------------------------------------------------ the starter


def _finished_only() -> dict:
    """The starter's record, and a chat on the computer whose job is over, to put away."""
    done = (WID, dict(WORK[1], status="done", finished_at="2026-10-25T10:30:00Z",
                      computer_session={"id": "session_macA", "at": "2026-10-25T10:00:00Z",
                                        "computer": "Studio Laptop"}))
    return _with(_db(done))


def test_a_starter_near_the_limit_is_replaced_at_a_ring_with_no_work_to_start(
        tmp_path, monkeypatch):
    _cloud(monkeypatch, tmp_path)
    monkeypatch.setenv("LJS_CHAT", STARTER["chat"])
    _session(monkeypatch, tmp_path / "claude", "starter", [40_000], [720_000])
    db = _finished_only()
    woke = json.loads(_run("starter-woke", _dump(db, tmp_path / "d"), "--now", NOW))
    due = _apply(db, woke["batches"])
    rec = computer.starter(due)
    assert rec["renew_at"] == NOW and rec["renew_tokens"] == 720_000
    # Rung for work to start on the computer: the old one starts it, since a fresh one needs
    # the person's OK first.
    queued = _with(_db(WORK))
    queued["meta"]["computer_starter"]["data"].update(renew_at=NOW, woke_at=NOW)
    later = T + timedelta(minutes=30)
    got = computer.route(queued, later, chat="session_helperEXAMPLE", envs=BRIDGE,
                         tools=EVERY_TOOL, url=URL, copy=COPY)
    assert got["route"] == "ring starter", got
    # Rung only to put a finished chat away: a fresh starter is made in its place.
    got = computer.route(due, later, chat="session_helperEXAMPLE", envs=BRIDGE,
                         tools=EVERY_TOOL, url=URL, copy=COPY)
    assert got["route"] == "make starter" and got["call"]["title"] == computer.STARTER_TITLE, got
    made = _apply(due, computer.starter_made(due, "session_starterNEW", later,
                                             str(tmp_path / "m")))
    new = computer.starter(made)
    assert new["chat"] == "session_starterNEW" and new["bell"] == "" and not new["renew_at"]
    assert new["gone"]["chat"] == STARTER["chat"] and new["gone"]["why"] == "renew"
    # The page asks the person once to archive the old one, which only they can do.
    assert computer.old_starter(new, {})["chat"] == STARTER["chat"]
    assert computer.state(made, later, envs=BRIDGE)["old_starter"]["chat"] == STARTER["chat"]
    # Woken all the same, the old one does nothing, and never writes the new one's record.
    again = json.loads(_run("starter-woke", _dump(made, tmp_path / "d2"), "--now", NOW))
    assert again == {"batches": [], "then": computer.STARTER_REPLACED}


def test_a_starter_below_the_limit_is_kept(tmp_path, monkeypatch):
    _cloud(monkeypatch, tmp_path)
    monkeypatch.setenv("LJS_CHAT", STARTER["chat"])
    # Grown by far more than the helper's RENEW_GROWTH, but far from the limit: each fresh one
    # asks the person's OK again, so it is kept.
    _session(monkeypatch, tmp_path / "claude", "starter", [40_000], [400_000])
    db = _finished_only()
    woke = json.loads(_run("starter-woke", _dump(db, tmp_path / "d"), "--now", NOW))
    assert not computer.starter(_apply(db, woke["batches"])).get("renew_at")
    got = computer.route(db, T + timedelta(minutes=30), chat="session_helperEXAMPLE",
                         envs=BRIDGE, tools=EVERY_TOOL, url=URL, copy=COPY)
    assert got["route"] == "ring starter", got


# ------------------------------------------------------------------ what a wake reads


def _narrowed(db: dict) -> dict:
    """The page's database as a wake reads it now: every work query of WAKE_READS, as the
    store answers it (page_reads._matches)."""
    wheres = [q["query"]["where"] for q in computer.WAKE_READS if q["collection"] == "work"]
    work = {k: v for k, v in (db.get("work") or {}).items()
            if any(page_reads._matches(v["data"], wh) for wh in wheres)}
    return dict(db, work=work)


def test_a_wake_reads_only_the_work_for_the_computer_and_judges_it_the_same(
        tmp_path, monkeypatch):
    steps = "\n".join(computer.listener_steps(URL, ME))
    prompt = computer.starter_prompt(URL, COPY)
    for text in (steps, prompt):
        assert '{"collection":"work","query":{"limit":1000,"where":[["to","==","computer"]]}}' \
            in text
        assert '"where":[["claimed_as","==","computer"]]' in text
        assert "once for each collection" not in text and "work, beats and meta" not in text
    # A search with two months of work, little of it the computer's.
    held = (WID + "b", _w("network", "Fernhill Freight", to="computer", status="running",
                          claimed_by="session_macA", claimed_as="computer",
                          claimed_at="2026-10-25T17:55:00Z", stage_at="2026-10-25T17:59:00Z"))
    lent = ("network~lent~1", _w("network", "Quarry Lane", status="needs_you",
                                 claimed_as="computer", needs={"signin": "linkedin"},
                                 asked_you_at="2026-10-25T17:58:00Z"))
    cloud = [(f"draft~{n}", _w("draft", f"Employer {n}", status="done",
                               claimed_by="session_helperEXAMPLE", claimed_as="cloud"))
             for n in range(40)]
    busy = ("draft~live", _w("draft", "Northwind", status="running",
                             claimed_by="session_helperEXAMPLE", claimed_as="cloud",
                             claimed_at="2026-10-25T17:55:00Z"))
    whole = _with(_db(WORK, FIRST_JOB, held, lent, busy, *cloud), LISTENER)
    part = _narrowed(whole)
    assert len(part["work"]) == 4 and len(whole["work"]) == 45
    assert computer.waiting(part, T) == computer.waiting(whole, T)
    assert computer.busy_there(part, T) == computer.busy_there(whole, T)
    _cloud(monkeypatch, tmp_path)
    for chat in (STARTER["chat"], "session_helperEXAMPLE"):
        a = computer.route(whole, T, chat=chat, envs=BRIDGE, tools=EVERY_TOOL, url=URL, copy=COPY)
        b = computer.route(part, T, chat=chat, envs=BRIDGE, tools=EVERY_TOOL, url=URL, copy=COPY)
        assert a == b, chat
    st = {k: v for k, v in computer.state(whole, T, envs=BRIDGE).items()}
    assert computer.state(part, T, envs=BRIDGE) == st
    _as(monkeypatch, "computer", tmp_path)
    a = computer.listener_woke(whole, ME, T, str(tmp_path / "a"))["next"]
    b = computer.listener_woke(part, ME, T, str(tmp_path / "b"))["next"]
    assert a == b and a.startswith("take:")
