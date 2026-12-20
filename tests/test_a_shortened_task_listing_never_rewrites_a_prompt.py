"""A scheduled task's prompt is never rewritten from a shortened listing.

The day's tidy-up is handed a listing of scheduled tasks that a chat may shorten (app.TIDY_GIVE
allows it), and a chat trimmed each prompt to its start. The plan read the trimmed prompt as a
stored prompt lacking the line that gets the copy's files, and proposed update_trigger with the
trimmed text plus that line: made, it would have overwritten the brief's real prompt with a
fragment (a person's chats, 2026-12). Tasks are matched by id, and a prompt that reads as
shortened (an ellipsis or a "truncated" mark, a cut mid-sentence, or the start of a prompt the
app itself stores) is never the base of an update. Invented ids.
"""
from __future__ import annotations

import datetime as dt
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import routines  # noqa: E402
import tidy  # noqa: E402

REPO = "example-owner/example-copy"
LIVE = "session_EXAMPLEPAGECHAT"
BRIEF_CHAT = "session_EXAMPLEBRIEFCHAT"
# A brief stored before the copy line existed: the plan rightly mends it when it is read whole.
OLD = routines.DEFAULT_STUB.format(label="morning brief", Label="Morning brief",
                                   prompt_file=routines.BRIEF_FILE, relay_id="")
REG = {"timezone": "Europe/London", "routines": [
    {"key": "morning_brief", "name": routines.BRIEF_NAME, "trigger_id": "trig_EXAMPLEBRIEF",
     "cron": "CRON_TZ=Europe/London 38 7 * * 1,4", "prompt_file": routines.BRIEF_FILE,
     "chat": {"session_id": BRIEF_CHAT, "title": routines.BRIEF_CHAT_TITLE, "own": True}}]}


def _plan(prompt):
    triggers = [{"id": "trig_EXAMPLEBRIEF", "name": routines.BRIEF_NAME, "enabled": True,
                 "persistent_session_id": BRIEF_CHAT, "session": BRIEF_CHAT,
                 "cron_expression": "CRON_TZ=Europe/London 38 7 * * 1,4", "prompt": prompt}]
    listener = {"chat": LIVE, "kind": "cloud", "helper": True}
    return tidy.plan([], triggers, {}, REG, listener, LIVE, REPO, dt.date(2026, 12, 20), set(),
                     set(), set(), now=dt.datetime(2026, 12, 20, 12, tzinfo=dt.timezone.utc))


def _updates(got):
    return [c for k in ("brief", "mend", "clean", "moves", "upkeep") for c in got.get(k) or []
            if c.get("tool") == "update_trigger" and "prompt" in c.get("args", {})]


def test_a_whole_old_prompt_is_still_mended():
    ups = _updates(_plan(OLD))
    assert ups and all(routines.COPY_MARK in c["args"]["prompt"] for c in ups), ups
    assert all(c["args"]["prompt"].endswith(OLD.split(". ", 1)[1]) for c in ups)


def test_a_truncated_prompt_never_yields_an_update():
    for cut in (OLD[:90] + "\u2026", OLD[:90] + "...", OLD[:90] + " [truncated]",
                OLD[:90],                                   # cut mid-sentence
                OLD.split(". ")[0] + ". Run `git fetch origin master`."):  # a whole-looking start
        assert not _updates(_plan(cut)), cut


def test_mend_alone_never_rewrites_a_shortened_prompt():
    rows = [{"id": "trig_EXAMPLEBRIEF", "name": routines.BRIEF_NAME, "enabled": True,
             "prompt": OLD[:120] + "\u2026"}]
    assert routines.mend(rows, REPO, named={"trig_EXAMPLEBRIEF"}) == []
    assert routines.shortened(OLD[:120] + "\u2026") and not routines.shortened(OLD)
