"""Someone set aside before anything went (`dropped`) whose log holds their reply is owed it.

The maintainer's copy, 2026-12-09: 22 contacts stored as dropped ("set aside before anything
was sent") had messages on the log, the history a LinkedIn download brought after they were
set aside; 20 had replied, one offering a time for a call, and none was on any list. The
check of who is still owed a read before a first note compared the log's direction with
"outbound", which the log never says ("out"), so they were never found written to; and
`state.py reopen` refused every one. Every person and employer here is invented.
"""
from __future__ import annotations

import datetime as dt
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.join(ROOT, "tests")]

import pytest  # noqa: E402

import schema  # noqa: E402
import state  # noqa: E402

TODAY = dt.date(2026, 10, 25)
CID = "fernhill_okonedo"
SET_ASIDE = "2026-10-21: no draft: advice only, no route to a role (the person, 2026-10-21)"


def _c(**kw):
    row = {k: "" for k in schema.CONTACT_COLUMNS}
    row.update({"contact_id": CID, "name": "Hal Okonedo", "company": "Fernhill Freight",
                "channel": "message", "status": "dropped", "outcome": SET_ASIDE,
                "found_via": "connections_export", **kw})
    return row


def _m(day, direction, text):
    return {"contact_id": CID, "date": day, "direction": direction, "channel": "message",
            "scenario": "", "summary": "from LinkedIn's export", "full_text": text, "subject": ""}


# The history the download brought two days after the note was set aside.
HISTORY = [_m("2026-09-08", "out", "Hi Hal, I build demand forecasts for freight teams."),
           _m("2026-09-25", "in", "Happy to chat. Could you do Thursday 2 October at 3pm?")]


def test_their_reply_on_the_log_is_owed_whatever_day_it_came():
    contacts, threads = [_c()], list(HISTORY)
    assert state.effective_status(contacts[0], threads) == "replied_needs_response"
    assert [i["kind"] for i in state.owed(contacts, threads, TODAY)] == ["reply"]
    # Still named by reconcile, so the stored status is put where the log stands.
    assert [p["derived"] for p in state.reconcile(contacts, threads)
            if p["reason"] == "dropped_but_written"] == ["replied_needs_response"]
    # "Do not reopen" on the row is the person's word, and holds.
    held = _c(notes="2026-10-21: do not reopen")
    assert state.effective_status(held, threads) == "dropped"


def test_our_message_alone_leaves_the_set_aside_standing():
    # We wrote last: nothing of theirs is waiting, and the person's "no draft" holds. Still a
    # finding for them to judge.
    contacts, threads = [_c()], HISTORY[:1]
    assert state.effective_status(contacts[0], threads) == "dropped"
    assert state.owed(contacts, threads, TODAY) == []
    assert [p["reason"] for p in state.reconcile(contacts, threads)
            if p["reason"] == "dropped_but_written"] == ["dropped_but_written"]


def test_a_reply_logged_by_command_moves_the_row(monkeypatch):
    monkeypatch.setattr(state, "_drop_draft", lambda cid: False)
    contacts, threads = [_c()], HISTORY[:1]
    state.received(contacts, threads, CID, "2026-10-24",
                   text="Sorry for the silence. Are you free next week for a call?")
    assert contacts[0]["status"] == "replied_needs_response"


def test_reopen_puts_a_set_aside_row_with_a_log_where_the_log_stands():
    contacts, threads = [_c()], HISTORY[:1]
    got = state.reopen(contacts, threads, CID, TODAY, "they were written to before")
    assert got["status"] == "awaiting_reply"
    assert "reopened 2026-10-25 from dropped" in got["notes"]
    contacts = [_c()]
    assert state.reopen(contacts, list(HISTORY), CID, TODAY, "their reply")["status"] == \
        "replied_needs_response"
    # Someone written to and closed is still never brought back this way.
    closed = [_c(status="closed")]
    with pytest.raises(ValueError):
        state.reopen(closed, list(HISTORY), CID, TODAY, "again")


@pytest.fixture
def where(tmp_path, monkeypatch):
    import app_state
    import person
    folder = tmp_path / "state"
    folder.mkdir()
    monkeypatch.setenv("LJS_STATE", str(folder))
    monkeypatch.setenv("LJS_PROFILE", app_state.profile_copy(str(tmp_path / "profile")))
    person.reset()
    yield folder
    person.reset()


def test_someone_with_a_message_on_the_log_is_never_owed_a_read_for_a_first_note(where):
    import app
    state.save_contacts([_c()], str(where / "network_contacts.csv"))
    state.save_threads(HISTORY[:1], str(where / "network_threads.csv"))
    assert app.unread_why(CID, {}, None) == "written to already"
