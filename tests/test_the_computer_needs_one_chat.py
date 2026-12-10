"""The person's computer needs one chat, "Last Job Search · Your computer", not two.

The maintainer, 2026-12-10: "there are so many chats", and "do we really need a computer link
chat as well as job search chat on computer, can the computer link chat not be served by
something else?". Until 4.20.0 the computer kept two: the starter ("Last Job Search · Computer
link", a cloud chat holding the one approval that starts chats on the computer) and the
computer's own chat (the listener). The starter lived on even once the listener took every job,
because the listener rang it after each job to land its save and to put chats away. Now:

- the listener rings nobody after a job: its save is landed by the next save made in the cloud
  (the page's chat, the brief, the daily tidy-up), and it puts the app's finished chats on the
  computer away itself;
- the chat that set the computer up stays as its own chat, so a new person never needs a
  starter while it lives, and a starter is made only when work waits, no own chat answers and
  no other way reaches the computer;
- an install that already has both is asked once, on its page, to archive the starter, and
  nothing rings it while the computer's own chat answers.

Every person, chat and computer here is invented.
"""
from __future__ import annotations

import json
import os
import sys
import time
import types
from datetime import timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.join(ROOT, "tests")]

import app_model  # noqa: E402
import computer  # noqa: E402
import land  # noqa: E402
from test_a_chat_lands_its_work_in_one_command import (copy, git, write)  # noqa: E402,F401
from test_a_computer_chat_is_seen_to_its_end import BELL, NOW, T, URL, _apply, _as  # noqa: E402
from test_a_tick_on_the_page_is_applied_once import _db  # noqa: E402
from test_an_old_computer_starter_is_asked_about_once import where  # noqa: E402,F401
from test_the_computer_side_just_works import BRIDGE  # noqa: E402
from test_the_computers_own_chat_takes_work_with_no_tap import (  # noqa: E402
    COPY, EVERY_TOOL, LISTENER, STARTER, WID, WORK, _cloud, _dump, _run, _with)

HELPER = "session_helperEXAMPLE"
LATER = T + timedelta(hours=1)


def _stale(db_kw=None) -> dict:
    return dict(LISTENER, stale_at=NOW, **(db_kw or {}))


def _no_starter(db: dict) -> dict:
    return dict(db, meta={k: v for k, v in db["meta"].items() if k != "computer_starter"})


def _helper_route(db, at=T, envs=BRIDGE, tools=EVERY_TOOL):
    return computer.route(db, at, chat=HELPER, envs=envs, tools=tools, url=URL, copy=COPY)


# ------------------------------------------------------------------ A. the listener rings nobody


def test_the_computers_own_chat_rings_no_starter_after_a_job(tmp_path, monkeypatch):
    _as(monkeypatch, "computer", tmp_path)
    db = _with(_db(), LISTENER)
    stay = computer.listener_become(db, LISTENER["chat"], str(tmp_path / "s.html"), T)
    assert stay.startswith("stay:") and BELL not in stay and "computer.py rung" not in stay
    assert not (tmp_path / "starter-bell.html").exists()
    assert computer.land_steps(db, str(tmp_path / "s.html"), T) == ""
    # A second chat there that finishes leaves the starter alone too: the listener puts it away.
    rang = _run("ring", _dump(db, tmp_path / "d"), "--chat", "session_macB", "--file",
                tmp_path / "b.html", "--now", NOW)
    assert rang.startswith("ring: nothing to do") and BELL not in rang


def test_finished_chats_are_put_away_by_the_listener_not_the_starter(tmp_path, monkeypatch):
    done = dict(WORK[1], status="done", finished_at=app_model.stamp(T - timedelta(hours=2)),
                computer_session={"id": "session_macA", "at": NOW, "computer": "Studio Laptop"})
    db = _with(_db((WID, done)), LISTENER)
    assert computer.waiting(db, LATER)["finished"] == [{"work": WID, "session": "session_macA"}]
    _cloud(monkeypatch, tmp_path)
    # A cloud chat with nothing queued wakes no starter while the computer's own chat answers.
    assert _helper_route(db, LATER)["route"] == "none"
    # With no live own chat, the starter is woken to put it away, as before.
    assert _helper_route(_with(_db((WID, done)), _stale()), LATER)["route"] == "ring starter"
    # The listener's own wake puts it away, through the desktop app, and records it.
    _as(monkeypatch, "computer", tmp_path)
    got = computer.listener_woke(db, LISTENER["chat"], LATER, str(tmp_path / "w"))
    assert "archivable \"$D/chats.json\"" in got["next"]
    assert f"archived \"$D\" --work {WID} --session session_macA" in got["next"]


def test_a_save_from_the_computer_is_landed_by_the_next_cloud_save(copy, capsys, monkeypatch):  # noqa: F811 (a fixture)
    """The real landing: a chat on the computer pushes its branch and stops there; the next
    save in the cloud with nothing of its own (the brief's, the tidy-up's) brings it in and
    lands it."""
    origin, chat, other = copy
    monkeypatch.setenv("CLAUDECODE", "1")
    monkeypatch.delenv("CLAUDE_CODE_REMOTE", raising=False)
    write(chat, "profile/notes.md", "people read on the computer\n")
    code = land.main(["--message", "People read"], root=str(chat), check=None,
                     sleep=lambda s: None)
    out = capsys.readouterr().out
    assert code == 0 and "the chat that answers the page in the cloud brings it to master" in out
    assert "create_pull_request" not in out
    # The brief's run in the cloud, with nothing to save of its own.
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")
    git(other, "switch", "-q", "-c", "claude/brief-1")
    from test_a_chat_lands_its_work_in_one_command import GREEN
    code = land.main(["--message", "Brief"], root=str(other), check=GREEN, sleep=lambda s: None)
    out = capsys.readouterr().out
    assert code == 0 and "land: brought in work that waited on origin/claude/chat-1" in out, out
    assert "land: ready claude/brief-1" in out
    assert "people read on the computer" in git(origin, "show",
                                                "claude/brief-1:profile/notes.md").stdout


def _days_ago(monkeypatch, days):
    when = "@%d +0000" % int(time.time() - days * 86400)
    monkeypatch.setenv("GIT_AUTHOR_DATE", when)
    monkeypatch.setenv("GIT_COMMITTER_DATE", when)


def test_a_save_from_the_computer_waits_past_a_week_for_a_cloud_save(copy, capsys, monkeypatch):  # noqa: F811 (a fixture)
    """With no save in the cloud for over a week, a computer chat's pushed branch was left
    behind for its age (OLD_DAYS) and never merged. Saved on the computer and touching no file
    master changed since, it still waits for the next one; any other old branch is left, as
    before, and so is a computer's once master changed its files."""
    origin, chat, other = copy
    monkeypatch.setenv("CLAUDECODE", "1")
    monkeypatch.delenv("CLAUDE_CODE_REMOTE", raising=False)
    _days_ago(monkeypatch, 9)
    # Committed by hand on the computer, then saved: marked all the same.
    write(chat, "profile/stories.md", "a story written on the computer\n")
    git(chat, "add", "-A")
    git(chat, "commit", "-q", "-m", "by hand")
    assert land.main(["--message", "Stories"], root=str(chat), check=None,
                     sleep=lambda s: None) == 0
    log = git(origin, "log", "--format=%B", "master..claude/chat-1").stdout
    assert log.count(land.COMPUTER_TRAILER) == 1 and "Saved on the computer" in log
    # Saved by the landing itself: its own commit carries it, with no empty one.
    write(chat, "profile/notes.md", "people read on the computer\n")
    assert land.main(["--message", "People read"], root=str(chat), check=None,
                     sleep=lambda s: None) == 0
    top = git(origin, "log", "-1", "--format=%B", "claude/chat-1").stdout
    assert top.startswith("People read") and land.COMPUTER_TRAILER in top
    # A cloud chat's branch just as old, touching a file nobody else did.
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")
    git(other, "switch", "-q", "-c", "claude/cloud-old")
    write(other, "profile/apart.md", "old cloud work\n")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "old cloud work")
    git(other, "push", "-q", "origin", "claude/cloud-old")
    for k in ("GIT_AUTHOR_DATE", "GIT_COMMITTER_DATE"):
        monkeypatch.delenv(k)
    capsys.readouterr()
    git(other, "switch", "-q", "master")
    assert land.fetch_waiting(str(other))
    assert land.waiting(str(other)) == ["origin/claude/chat-1"]
    assert list(land.left_behind(str(other))) == ["origin/claude/cloud-old"]
    # Master changes the computer's file: left, as any old branch is.
    write(other, "profile/notes.md", "changed in the cloud\n")
    git(other, "commit", "-qam", "notes changed")
    git(other, "push", "-q", "origin", "master")
    assert land.fetch_waiting(str(other))
    assert land.waiting(str(other)) == []
    assert sorted(land.left_behind(str(other))) == ["origin/claude/chat-1",
                                                    "origin/claude/cloud-old"]


# ------------------------------------------------------------------ B. the setup chat stays


def test_the_setup_chat_becomes_the_computers_own_chat(tmp_path, monkeypatch):
    _as(monkeypatch, "computer", tmp_path)
    db = _no_starter(_with(_db()))
    bell = tmp_path / "lb.html"
    said = computer.become_listener(db, "local-setupEXAMPLE", str(bell), T)
    assert said.startswith("stay:") and "--setup" in said and "listener-ready" in said
    assert computer.LISTENER_TITLE in said and "listener-named" in said
    assert "listener-wait" in said and "<title>" + computer.LISTENER_BELL_TITLE in \
        bell.read_text(encoding="utf-8")
    became = _apply(db, computer.listener_ready(db, "local-setupEXAMPLE", "https://claude.ai/"
                                                "artifact/lb", "Studio Laptop", T,
                                                str(tmp_path / "r"), setup=True))
    rec = computer.listener(became)
    assert rec["setup"] and computer.listener_live(became, LATER)
    # Under the desktop app's name for it, it is never put away as the setup chat, until it
    # says it renamed itself.
    old = app_model.stamp(T - timedelta(days=1))
    listing = [{"title": "Open my job search on this computer.", "status": "idle",
                "updated_at": old}]
    keep, gone = computer.keep_listener(became, "session_other", LATER)
    assert computer.archivable(listing, True, LATER, keep=keep, old_listener=gone) == []
    assert len(computer.archivable(listing, True, LATER)) == 1          # as before, otherwise
    # Work for the computer now rings it: no starter is made.
    _cloud(monkeypatch, tmp_path)
    queued = dict(became, work=_db(WORK)["work"])
    assert _helper_route(queued)["route"] == "ring computer chat"
    # Another own chat that answers, or a cloud chat: nothing to do.
    _as(monkeypatch, "computer", tmp_path)
    assert computer.become_listener(_with(_db(), LISTENER), "local-other", str(bell), T) == ""
    _as(monkeypatch, "cloud", tmp_path)
    assert computer.become_listener(db, "session_cloud", str(bell), T) == ""


def test_the_setups_test_read_ends_by_staying(tmp_path, monkeypatch):
    _as(monkeypatch, "computer", tmp_path)
    import app_setup
    monkeypatch.setattr(app_setup, "page_record", lambda: {"url": URL})
    monkeypatch.setattr(computer, "ready", lambda name, today: "ready: done")
    out = _run("ready", "--name", "Studio Laptop")
    assert "become-listener" in out and URL in out
    doc = open(os.path.join(ROOT, "COMPUTER.md"), encoding="utf-8").read()
    assert "computer.py become-listener" in doc


def test_the_starter_is_made_only_where_no_own_chat_answers(tmp_path, monkeypatch):
    _cloud(monkeypatch, tmp_path)
    live = _no_starter(_with(_db(WORK), LISTENER))
    assert _helper_route(live)["route"] == "ring computer chat"
    stale = _no_starter(_with(_db(WORK), _stale()))
    assert _helper_route(stale)["route"] == "make starter"
    # A scheduled task on the computer takes it anyway: no starter is made for it.
    from test_the_computer_side_just_works import _beat
    tasked = dict(stale, chats=_beat(task=True))
    assert _helper_route(tasked)["route"] == "computer task"


# ------------------------------------------------------------------ C. an install with both


def _ctx(st):
    return types.SimpleNamespace(_got={"computer": st})


def test_the_starter_is_asked_about_once_where_the_computers_own_chat_answers(
        where, tmp_path, monkeypatch):  # noqa: F811 (a fixture)
    import app_setup
    _cloud(monkeypatch, tmp_path)
    db = _with(_db(), LISTENER)
    st = computer.state(db, T, envs=BRIDGE, names={})
    (old,) = st["old_starters"]
    assert old["chat"] == STARTER["chat"] and old["why"] == "unneeded"
    targets: dict = {}
    (card,) = app_model._old_starter_card(_ctx(st), targets)
    assert card["id"] == "q-old-starter" and card["title"] == "One chat you no longer need"
    assert computer.OLD_STARTER_TITLE in card["body"] and computer.LISTENER_TITLE in card["body"]
    assert "Claude can't archive it" in card["body"] and "tap Done" in card["body"]
    import claude_surfaces
    assert card["steps"] == [ln for ln in claude_surfaces.steps("cloud-chat-archive", page=True)
                             if ln[:1].isdigit()]
    assert targets["q-old-starter"]["key"] == computer.OLD_STARTER_SAID + STARTER["chat"]
    # Asked once: their Done is kept, and the card never comes back for it.
    app_setup.save_said(computer.OLD_STARTER_SAID + STARTER["chat"], NOW)
    assert app_model._old_starter_card(_ctx(st), {}) == []
    # Archived, nothing breaks: with work waiting the own chat is rung; once it is gone, a new
    # starter is made, never the archived one rung.
    assert _helper_route(_with(_db(WORK), LISTENER))["route"] == "ring computer chat"
    assert _helper_route(_with(_db(WORK), _stale()))["route"] == "make starter"


def test_no_card_where_no_own_chat_answers(where, tmp_path, monkeypatch):  # noqa: F811 (a fixture)
    _cloud(monkeypatch, tmp_path)
    st = computer.state(_with(_db(), _stale()), T, envs=BRIDGE, names={})
    assert st["old_starters"] == []
    assert app_model._old_starter_card(_ctx(st), {}) == []
    st = computer.state(_no_starter(_with(_db(), LISTENER)), T, envs=BRIDGE, names={})
    assert st["old_starters"] == []


def test_no_card_where_the_own_chat_has_not_answered_for_a_week(where, tmp_path, monkeypatch):  # noqa: F811 (a fixture)
    """A listener never rung counts as live however old; the card asks only while it answered
    or became ready within the last week."""
    _cloud(monkeypatch, tmp_path)
    old = app_model.stamp(T - timedelta(days=30))
    quiet = dict(LISTENER, ready_at=old, answered_at=old, kept_at=old)
    db = _with(_db(), quiet)
    assert computer.listener_live(db, T)
    assert computer.state(db, T, envs=BRIDGE, names={})["old_starters"] == []
    # Answered six days ago: asked.
    lately = app_model.stamp(T - timedelta(days=6))
    st = computer.state(_with(_db(), dict(quiet, answered_at=lately)), T, envs=BRIDGE, names={})
    assert [o["why"] for o in st["old_starters"]] == ["unneeded"]


# ------------------------------------------------------------------ H. an unconfirmed bell


def _unwatched(db: dict, **kw) -> dict:
    """A starter recorded before its watch was asked (4.20.0 and before): a bell, ready, no
    watched_at."""
    old = dict(STARTER, **kw)
    old.pop("watched_at", None)
    return dict(db, meta=dict(db["meta"], computer_starter={"data": old, "version": 3}))


def test_a_starter_whose_bell_watch_was_never_confirmed_is_rung_once_then_looked_at(
        tmp_path, monkeypatch):
    """Never rung since it was ready (someone set up on an older version with no computer job
    since), it is rung, never looked at and replaced while idle; a ring it never woke for has it
    looked at; one it woke for makes it trusted."""
    _cloud(monkeypatch, tmp_path)
    db = _unwatched(_with(_db(WORK), _stale()))
    assert computer.bell_trusted(db)
    assert _helper_route(db)["route"] == "ring starter"
    # Rung once and not answered: on its way while the ring is new, then looked at.
    rung = _apply(db, json.loads(_run("rung", _dump(db, tmp_path / "d1"), "--now",
                                      NOW))["batches"])
    assert not computer.bell_trusted(rung)
    assert _helper_route(rung, T + timedelta(minutes=1))["route"] == "starter rung"
    later = T + timedelta(seconds=computer.RING_S + 60)
    assert _helper_route(rung, later)["route"] == "check starter"
    # It woke for that ring: trusted, and rung as ever.
    woke = _apply(rung, computer.starter_woke(rung, T + timedelta(minutes=2),
                                              str(tmp_path / "w")))
    assert computer.bell_trusted(woke) and _helper_route(woke, later)["route"] == "ring starter"
    # Confirmed: rung as ever.
    db["meta"]["computer_starter"]["data"]["watched_at"] = STARTER["ready_at"]
    assert computer.bell_trusted(db) and _helper_route(db)["route"] == "ring starter"


def test_an_unwatched_starter_never_rung_is_rung_to_put_finished_chats_away(
        tmp_path, monkeypatch):
    done = dict(WORK[1], status="done", finished_at=app_model.stamp(T - timedelta(hours=2)),
                computer_session={"id": "session_macA", "at": app_model.stamp(
                    T - timedelta(hours=3)), "computer": "Studio Laptop"})
    _cloud(monkeypatch, tmp_path)
    # Its chat started before the starter was ready, so nothing since says it answers.
    db = _unwatched(_with(_db((WID, done)), _stale()), ready_at=app_model.stamp(
        T - timedelta(hours=2)))
    assert computer.waiting(db, LATER)["finished"]
    assert _helper_route(db, LATER)["route"] == "ring starter"


# ------------------------------------------------------------------ I. the computer seen on


def test_a_wake_of_the_computers_own_chat_says_the_computer_is_on(tmp_path, monkeypatch):
    _as(monkeypatch, "computer", tmp_path)
    import place
    monkeypatch.setattr(place, "place_record", lambda: {"works_on": "computer"})
    db = _with(_db(), LISTENER, kept_at=NOW)
    got = computer.listener_woke(db, LISTENER["chat"], T, str(tmp_path / "w"))
    alive = [p for p in got["batches"] if "alive" in os.path.basename(p)]
    assert alive, got["batches"]
    body = json.load(open(alive[0], encoding="utf-8"))[0]
    assert body["op"] == "set" and body["doc_id"] == computer.beat_id(computer.this_computer())


# ------------------------------------------------------------------ an install of 4.20.0


def test_an_install_of_4_20_ends_up_right_after_one_update(where, tmp_path, monkeypatch):  # noqa: F811 (a fixture)
    """A starter recorded with no watch confirmed, and a computer's own chat asked once to
    rename itself, still called "Job search: on your computer": the first drawing of the page
    asks once about the starter, nothing rings it, and the own chat's next wake asks it to
    rename itself again."""
    _cloud(monkeypatch, tmp_path)
    starter = {k: v for k, v in STARTER.items() if k != "watched_at"}
    own = dict(LISTENER, title="Job search: on your computer",
               named_at=app_model.stamp(T - timedelta(days=20)))
    db = _with(_db(WORK), own)
    db["meta"]["computer_starter"] = {"data": starter, "version": 3}
    st = computer.state(db, T, envs=BRIDGE, names={})
    assert [o["why"] for o in st["old_starters"]] == ["unneeded"]
    assert app_model._old_starter_card(_ctx(st), {})
    got = _helper_route(db)
    assert got["route"] == "ring computer chat" and BELL not in json.dumps(got)
    _as(monkeypatch, "computer", tmp_path)
    woke = computer.listener_woke(db, LISTENER["chat"], T, str(tmp_path / "w"))
    assert f"rename this chat to “{computer.LISTENER_TITLE}”" in woke["next"]
    stay = computer.listener_become(db, LISTENER["chat"], str(tmp_path / "s.html"), T)
    assert BELL not in stay


def test_a_line_shown_from_the_computer_says_the_computer_is_on(tmp_path, monkeypatch, capsys):
    """`app.py busy` from a chat on the computer: its line, and the computer's heartbeat made
    or refreshed, so the page never says the computer is not seen while a chat works there."""
    import app
    import place
    _as(monkeypatch, "computer", tmp_path)
    monkeypatch.setattr(place, "place_record", lambda: {"works_on": "computer"})
    dump = _dump(_with(_db(), LISTENER), tmp_path / "d")
    a = types.SimpleNamespace(dump=dump, line="Reading three profiles", done=False,
                              chat="local-macEXAMPLE", kind="computer", out="", now=NOW)
    assert app.cmd_busy(a) == 0
    got = json.loads(capsys.readouterr().out)
    names = [os.path.basename(p) for p in got["batches"]]
    assert any("alive" in n for n in names), names
