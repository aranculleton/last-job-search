"""Every line of the owed list says what to do.

The maintainer's copy, 2026-12-09: `open_actions.py --due` printed "do: " with nothing after
it for three people waiting on a reply (the brief's Next three) and for several people on
hold. The row's own step is said where one is due; else what is owed, by its kind, with the
command that drafts it; a hold says nothing goes while it stands. A hold on the row itself
("Hold until <day>") owes no follow-up at all until its day, in state.owed as in the due list.
Invented people.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network")]

import open_actions  # noqa: E402
import state  # noqa: E402

TODAY = "2026-03-20"


def _contact(cid, **kw):
    row = {"contact_id": cid, "name": kw.pop("name", "Ana Rook"), "company": "Kestrel Mutual",
           "title": "", "status": "", "next_action": "", "next_action_due": "", "notes": ""}
    row.update(kw)
    return row


def _t(cid, date, direction, text):
    return {"contact_id": cid, "date": date, "direction": direction, "channel": "message",
            "summary": "logged", "full_text": text}


def _do_lines(contacts, threads):
    items = open_actions.due_items(contacts, threads, [], TODAY)
    text = open_actions.render_due(items, TODAY)
    return items, [ln.strip() for ln in text.splitlines() if ln.strip().startswith("do:")]


def test_a_reply_owed_with_no_step_on_the_row_says_to_reply():
    contacts = [_contact("kestrel_rook", status="replied_needs_response")]
    threads = [_t("kestrel_rook", "2026-03-02", "out", "Hi Ana, a first note."),
               _t("kestrel_rook", "2026-03-06", "in", "Happy to talk next week.")]
    items, lines = _do_lines(contacts, threads)
    assert [i["kind"] for i in items] == ["reply"]
    assert lines == ["do: reply to their message of 2026-03-06: python3 "
                     "tools/network/reply.py prepare kestrel_rook"], lines


def test_a_held_follow_up_says_nothing_goes_while_it_is_held():
    # Held by the person's own rule: an employer the example person's bar turns down.
    contacts = [_contact("saltmarsh_castellan", name="Juno Castellan", company="Saltmarsh Casino",
                         status="awaiting_reply")]
    threads = [_t("saltmarsh_castellan", "2026-02-20", "out", "Hi Juno, a first note about "
                  "the planning team.")]
    items, lines = _do_lines(contacts, threads)
    assert [(i["kind"], bool(i["held"])) for i in items] == [("nudge", True)], items
    assert lines == [
        "do: nothing while it is held; if the hold ends, one follow-up to your message of "
        "2026-02-20: python3 tools/followup_drafts.py --contact saltmarsh_castellan"], lines


def test_no_do_line_is_ever_blank():
    contacts = [_contact("kestrel_rook", status="replied_needs_response"),
                _contact("saltmarsh_castellan", name="Juno Castellan", company="Saltmarsh Casino",
                         status="awaiting_reply"),
                _contact("larkspur_wren", name="Wren Halloway", company="Larkspur Retail",
                         status="awaiting_reply")]
    threads = [_t("kestrel_rook", "2026-03-06", "in", "Happy to talk next week."),
               _t("saltmarsh_castellan", "2026-02-20", "out", "Hi Juno, a first note."),
               _t("larkspur_wren", "2026-02-20", "out", "Hi Wren, a first note.")]
    _items, lines = _do_lines(contacts, threads)
    assert len(lines) == 3 and all(ln != "do:" and len(ln) > len("do: ") for ln in lines), lines


def test_a_nothing_owed_come_due_says_to_look_again():
    contacts = [_contact("kestrel_rook", status="replied_needs_response")]
    threads = [_t("kestrel_rook", "2026-03-02", "out", "Hi Ana, a first note."),
               _t("kestrel_rook", "2026-03-04", "in", "Thanks, I'll come back to you after "
                                                      "the panel.")]
    state.no_reply(contacts, threads, "kestrel_rook", "they will come back after the panel",
                   "2026-03-04", look_again="2026-03-18")
    _items, lines = _do_lines(contacts, threads)
    assert len(lines) == 1 and lines[0].startswith(
        "do: look again at their message of 2026-03-04, which your note marked as needing no "
        "answer"), lines
    assert "state.py no-reply kestrel_rook" in lines[0]


def test_a_follow_up_under_a_hold_on_the_row_is_not_owed_until_it_lifts():
    # The maintainer's copy, 2026-12-09: a referrer whose row said "Hold until 2026-12-11" was
    # listed for a nudge by state.owed, which the due list read as held.
    contacts = [_contact("larkspur_castellan", name="Juno Castellan", company="Larkspur Retail",
                         status="awaiting_reply", next_action="Hold until 2026-04-01")]
    threads = [_t("larkspur_castellan", "2026-02-20", "out", "Hi Juno, a first note about "
                  "the planning team.")]
    assert state.owed(contacts, threads, TODAY) == []
    assert open_actions.due_items(contacts, threads, [], TODAY) == []
    # The day it lifts, the follow-up is owed again.
    assert [i["kind"] for i in state.owed(contacts, threads, "2026-04-01")] == ["nudge"]
    # A hold with no end holds until the person changes it.
    contacts[0]["next_action"] = "On hold: waiting to hear about the round"
    assert state.owed(contacts, threads, "2026-06-01") == []
