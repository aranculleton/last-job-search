""""No more messages to <name>" on the page holds every follow-up the app offers, whatever is
logged after it, until the person opens them again on purpose.

The maintainer's copy, 2026-12-09: a person stopped on the page (person.stop, 5 November) had
their message brought back and answered; a chat set the row back "for this reply", the reply
went from the page, the row went back to waiting with a follow-up dated, and the brief and the
follow-up pack drafted a nudge to the person the stop was for. A reply they are owed is still
theirs to send; a chase never is. Every person and employer here is invented.
"""
import datetime
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.join(ROOT, "tests")]

import pytest  # noqa: E402

import schema  # noqa: E402
import state  # noqa: E402

CID = "fernhill_quillan"


@pytest.fixture
def where(tmp_path, monkeypatch):
    import app_state
    import person
    folder = tmp_path / "state"
    folder.mkdir()
    monkeypatch.setenv("LJS_STATE", str(folder))
    monkeypatch.setenv("LJS_PROFILE", app_state.profile_copy(str(tmp_path / "profile")))
    monkeypatch.setattr(schema, "FOLLOW_UP_DAYS", 14)
    monkeypatch.setattr(schema, "MAX_UNANSWERED", 2)
    monkeypatch.setattr(schema, "QUIET_AFTER_SEND_DAYS", 0)
    monkeypatch.setattr(schema, "limits_now", lambda: schema.LIMITS)
    person.reset()
    yield folder
    person.reset()


def _write(folder, status, msgs):
    row = {k: "" for k in schema.CONTACT_COLUMNS}
    row.update({"contact_id": CID, "name": "Odo Quillan", "company": "Fernhill Freight",
                "channel": "connection", "status": status, "first_contacted": "2026-08-27",
                "notes": "2026-10-23: added from the LinkedIn export"})
    state.save_contacts([row], str(folder / "network_contacts.csv"))
    state.save_threads(msgs, str(folder / "network_threads.csv"))


def _msg(day, direction, text, scenario=""):
    return {"contact_id": CID, "date": day, "direction": direction,
            "channel": "connection" if scenario.startswith("connection") else "message",
            "scenario": scenario, "summary": text[:40], "full_text": text, "subject": ""}


def _run(day, target, value):
    run = types.SimpleNamespace(target=dict(target), value=dict(value), at=None,
                                day=datetime.date.fromisoformat(day))
    run.words = lambda k="why": " ".join(str(run.value.get(k) or "").split())
    run.on = lambda k="on": str(run.value.get(k) or day)
    return run


def _book(folder):
    contacts = state.load_contacts(str(folder / "network_contacts.csv"))
    threads = state.load_threads(str(folder / "network_threads.csv"))
    return contacts, threads


def _held_on(folder, day):
    """Each item owed to them on `day`, with what holds it (open_actions._hold_by_rule), and
    what the follow-up pack says of a nudge (followup_drafts.held_by_rule)."""
    import followup_drafts
    import open_actions
    contacts, threads = _book(folder)
    items = [i for i in open_actions.due_items(contacts, threads, [], day)
             if i.get("contact_id") == CID]
    mine = [t for t in threads if t["contact_id"] == CID]
    return items, followup_drafts.held_by_rule(contacts[0], mine, "nudge", today=day)


def _stop_then_answer(folder):
    import app_actions
    _write(folder, "replied_needs_response", [
        _msg("2026-08-27", "out", "Hi Odo, I build demand forecasts for freight teams.",
             "connection_note"),
        _msg("2026-10-30", "in", "Happy to have a quick chat some time.")])
    # "No more messages to Odo" on the page: the page's own words for "not the right person".
    got = app_actions._person_stop(_run("2026-11-05", {"kind": "person", "contact": CID},
                                        {"why": "not the right person, said on the page",
                                         "scope": "person"}))
    assert got["note"] == "No more messages to Odo."
    contacts, _ = _book(folder)
    assert contacts[0]["status"] == "closed"
    assert state.stop_said(contacts[0]) == datetime.date(2026, 11, 5)
    # Their message brought back, and a chat set the row back to answer it, as the
    # maintainer's chat did: "the stop is lifted for this reply".
    assert state.main(["set", CID, "--status", "replied_needs_response", "--next-action",
                       "Reply to Odo's offer to chat", "--note",
                       "the 5 November stop is lifted for this reply", "--today",
                       "2026-11-10"]) == 0
    return app_actions


def test_a_reply_after_a_stop_is_offered_and_the_nudge_after_it_never_is(where, capsys):
    app_actions = _stop_then_answer(where)
    # The chat is told the stop still stands for anything but the reply.
    assert "still no follow-ups: you said no more messages to them on 2026-11-05" \
        in capsys.readouterr().out
    # The reply they are owed is theirs to send.
    items, _ = _held_on(where, "2026-11-10")
    assert [(i["kind"], i["held"]) for i in items] == [("reply", [])], items
    # The reply goes from the page, drafted as the answer to them.
    got = app_actions._msg_sent(_run("2026-11-10", {"kind": "message", "contact": CID,
                                                    "msg_kind": "reply"},
                                     {"kind": "reply", "channel": "linkedin_message",
                                      "text": "Thanks Odo, Tuesday at 10 works for me."}))
    # Said plainly on the page: no follow-up comes of it.
    assert "No follow-up will be offered: you said no more messages to Odo" in got["note"], got
    assert "Next:" not in got["note"], got
    contacts, _ = _book(where)
    assert contacts[0]["status"] == "awaiting_reply"
    assert contacts[0]["next_action_due"] == "", "no follow-up day on a stopped row"
    # Past the person's 14 days: nothing to chase on To do, the brief or the follow-up pack.
    items, pack = _held_on(where, "2026-11-25")
    assert items, "listed, so the hold is said, never silently dropped"
    for i in items:
        assert (i.get("rule") or {}).get("why") == "stopped", i
        # "5 Nov", with its year once the clock has moved into another (Everywhere's legs).
        assert len(i["held"]) == 1 and i["held"][0].startswith(
            "You said no more messages to them on 5 Nov"), i
    assert pack.startswith("You said no more messages to them on 5 Nov"), pack
    # Their next message is owed a reply as any other.
    contacts, threads = _book(where)
    threads.append(_msg("2026-11-26", "in", "Sorry, Tuesday is gone now. Thursday?"))
    contacts[0]["status"] = state.derive_status([t for t in threads if t["contact_id"] == CID])
    state.save_contacts(contacts, str(where / "network_contacts.csv"))
    state.save_threads(threads, str(where / "network_threads.csv"))
    items, _ = _held_on(where, "2026-11-26")
    assert [(i["kind"], i["held"]) for i in items] == [("reply", [])], items


def test_only_the_person_opening_them_again_lifts_a_stop(where):
    app_actions = _stop_then_answer(where)
    app_actions._msg_sent(_run("2026-11-10", {"kind": "message", "contact": CID,
                                              "msg_kind": "reply"},
                               {"kind": "reply", "channel": "linkedin_message",
                                "text": "Thanks Odo, Tuesday at 10 works for me."}))
    # A chat changing the row again, without the person's word, lifts nothing.
    assert state.main(["set", CID, "--status", "awaiting_reply", "--today", "2026-11-12"]) == 0
    contacts, _ = _book(where)
    assert state.stop_said(contacts[0]) == datetime.date(2026, 11, 5)
    # The person changes it on the page (person.status, the undo of the stop among them).
    app_actions._person_status(_run("2026-11-12", {"kind": "person", "contact": CID},
                                    {"status": "awaiting_reply"}))
    contacts, _ = _book(where)
    assert state.stop_said(contacts[0]) is None
    assert state.STOP_LIFTED in contacts[0]["notes"]
    _items, pack = _held_on(where, "2026-11-25")
    assert pack == ""
    # And a chat on their word: state.py set --reopen.
    app_actions._person_stop(_run("2026-11-26", {"kind": "person", "contact": CID},
                                  {"why": "not the right person, said on the page"}))
    contacts, _ = _book(where)
    assert state.stop_said(contacts[0]) == datetime.date(2026, 11, 26)
    assert state.main(["set", CID, "--reopen", "--today", "2026-11-27"]) == 0
    contacts, _ = _book(where)
    assert state.stop_said(contacts[0]) is None


def test_a_first_note_logged_after_a_stop_dates_no_follow_up(where):
    import app_actions
    _write(where, "not_contacted", [])
    app_actions._person_stop(_run("2026-11-05", {"kind": "person", "contact": CID}, {}))
    contacts, threads = _book(where)
    # The engine's own words when none came with it, read as a stop.
    assert state.STOP_NOTE in contacts[0]["notes"]
    state.sent(contacts, threads, CID, "2026-11-10", text="Hi Odo, I build forecasts.")
    assert contacts[0]["status"] == "awaiting_reply"
    assert contacts[0]["next_action_due"] == ""
    import surface
    mine = [t for t in threads if t["contact_id"] == CID]
    got = surface.held(contacts[0], mine, "awaiting_reply", today="2026-12-01")
    assert got and got["why"] == "stopped", got


def test_stops_already_on_a_row_are_read_in_the_words_the_page_wrote_them():
    # The backlog an update meets: rows stopped on the page before this, in each of its words,
    # and a chat's "lifted for this reply" after one, which lifts nothing.
    def row(notes):
        return {"notes": notes}
    assert state.stop_said(row("2026-11-05: not the right person, said on the page; "
                               "2026-11-10: the 5 November stop is lifted for this reply")) \
        == datetime.date(2026, 11, 5)
    assert state.stop_said(row("2026-11-05: no more messages, said on the page")) \
        == datetime.date(2026, 11, 5)
    assert state.stop_said(row("2026-11-05: not interested in Fernhill Freight any more")) \
        == datetime.date(2026, 11, 5)
    # In touch another way is no stop, nor a note that only mentions the words.
    assert state.stop_said(row("2026-11-05: already in touch another way")) is None
    assert state.stop_said(row("2026-11-05: met at a meetup; said no more messages were "
                               "needed")) is None
    assert state.stop_said(row("2026-11-05: not the right person, said on the page; "
                               f"2026-11-08: {state.STOP_LIFTED}")) is None
