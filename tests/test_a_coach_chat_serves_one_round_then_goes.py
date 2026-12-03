"""Issue 371, item 4: a person in a live process needed one chat given to a single high-stakes
round (research, daily coaching, mocks). The app starts one from the page for a booked round,
gives it the interview standard and the round's prep files, and puts it away after the round,
so it never holds a place for the rest of the process the way a campaign chat did.

The search is invented (tests/test_interview_pack.py's): a technical interview booked for
14 March 2026.
"""
from __future__ import annotations

import io
import json
import os
import sys
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.join(ROOT, "tests")]

import coach_chat as C  # noqa: E402
from test_interview_pack import COMPANY, ROLE, app  # noqa: E402,F401

BEFORE, DAY, AFTER, GONE = "2026-03-10", "2026-03-14", "2026-03-15", "2026-03-16"


def _run(*args) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        rc = C.main(list(args))
    return rc, out.getvalue()


def test_start_prints_one_chat_for_the_booked_round_with_the_standard(app):  # noqa: F811
    rc, out = _run("start", COMPANY, "--chat", "session_parent", "--today", BEFORE)
    assert rc == 0, out
    line = next(ln for ln in out.splitlines() if ln.startswith("1. create_session "))
    call = json.loads(line[len("1. create_session "):])
    assert call["title"] == "Last Job Search · Coach: %s, Technical interview" % COMPANY
    p = call["prompt"]
    assert "Technical interview, on 2026-03-14" in p and "session_parent" in p
    assert ".claude/commands/interview.md" in p and "## The interview standard" in p
    assert C.PROMPT_FILE in p and "outcome.md" in p and "interview_live.json" in p
    assert "put this chat away the day after the round" in p.replace("puts this chat away",
                                                                     "put this chat away")
    assert call["permission_mode"] and call["source_url"].startswith("https://github.com/")
    assert "coach_chat.py record" in out
    # What the person reads says nothing of chats or helpers.
    said = out.split("3. ", 1)[1]
    assert "Coach: %s, Technical interview" % COMPANY in said
    for word in ("chat list", "helper", "another chat"):
        assert word not in said.split("A refused")[0], word


def test_it_is_kept_until_the_day_after_its_round_then_the_tidy_up_lets_it_go(app):  # noqa: F811
    assert _run("record", COMPANY, "--coach", "session_coach", "--today", BEFORE)[0] == 0
    with open(os.path.join(app, C.COACH_FILE), encoding="utf-8") as fh:
        assert json.load(fh) == {"chat": "session_coach", "stage": "Technical interview",
                                 "date": DAY, "started": BEFORE}
    for day in (BEFORE, DAY, AFTER):
        assert "session_coach" in C.live_chats(today=day), day
    assert C.live_chats(today=GONE) == {}
    # The daily tidy-up keeps what live_chats names, and only that.
    import tidy
    real = C._today
    try:
        C._today = lambda today=None: real(today or AFTER)
        assert "session_coach" in tidy._campaign_chats()
        C._today = lambda today=None: real(today or GONE)
        assert "session_coach" not in tidy._campaign_chats()
    finally:
        C._today = real


def test_one_coach_per_round_and_none_without_a_booked_round(app):  # noqa: F811
    _run("record", COMPANY, "--coach", "session_coach", "--today", BEFORE)
    rc, out = _run("start", COMPANY, "--chat", "session_parent", "--today", BEFORE)
    assert rc == 1 and "already has its coach" in out and "create_session" not in out
    rc, out = _run("start", COMPANY, "--chat", "session_parent", "--today", GONE)
    assert rc == 1 and "no round with %s is booked" % COMPANY in out
    rc, out = _run("start", "Nobody Ltd", "--chat", "session_parent", "--today", BEFORE)
    assert rc == 1 and "no live interview process" in out


def test_the_page_finds_the_round_by_its_interview_id(app):  # noqa: F811
    import interview_round
    iid = interview_round.interview_id(COMPANY, ROLE)
    rc, out = _run("start", "--interview", iid, "--chat", "session_parent", "--today", BEFORE)
    assert rc == 0 and "create_session" in out, (iid, out)


def test_the_page_asks_for_it_and_the_chat_that_answers_knows_what_to_do():
    with open(os.path.join(ROOT, "templates", "app", "app.js"), encoding="utf-8") as fh:
        js = fh.read()
    assert 'btn("A coach for this round", () => askCoach(iv)' in js
    assert 'ref: "coach"' in js
    with open(os.path.join(ROOT, ".claude", "skills", "app", "work.md"), encoding="utf-8") as fh:
        work = fh.read()
    assert "`ref: coach`" in work and "coach_chat.py start --interview" in work
    with open(os.path.join(ROOT, ".claude", "commands", "interview.md"), encoding="utf-8") as fh:
        command = fh.read()
    assert "## A coach for one round" in command


def test_two_chats_keep_the_newer_coach_record():
    import merge_state
    rule = merge_state.JSON_FILES["documents/applications/*/coach.json"]
    assert rule["whole"] == ("",) and rule["stamps"] == ("started",)
