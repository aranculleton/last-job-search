"""The connection requests nobody accepted are one count, said truly, on a card that is a chore.

The maintainer's copy, 2026-12-09: To do's "withdraw old connection requests" card was titled
"<a name>, <a name> and 508 more" (about 510) over a list of its own of 609; the brief said 609
and the LinkedIn card 412 (a count kept from the day of the download); it said "nobody
accepted them in 3 weeks" over requests 27 weeks old; and it was dated by its oldest request,
so it read 171 days late and came before everything owed to someone. Every person and
employer here is invented; two share a first name.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.join(ROOT, "tests")]

import pytest  # noqa: E402

import schema  # noqa: E402
import state  # noqa: E402

TODAY = dt.date(2026, 12, 9)
NOW = "2026-12-09T12:00:00Z"
# (id, name, the day the request went): 27 weeks down to 3.
SENT = [("fernhill_halloway", "Wren Halloway", "2026-06-03"),
        ("kestrel_allard", "Wren Allard", "2026-06-03"),
        ("larchway_pym", "Cato Pym", "2026-07-22"),
        ("larchway_lowe", "Odile Lowe", "2026-09-30"),
        ("quillmere_soto", "Bram Soto", "2026-11-04"),
        ("fennick_ardent", "Ilsa Ardent", "2026-11-11"),
        ("larkspur_pell", "Quinn Pell", "2026-11-17")]


@pytest.fixture
def where(tmp_path, monkeypatch):
    import app_state
    import person
    folder = tmp_path / "state"
    folder.mkdir()
    monkeypatch.setenv("LJS_STATE", str(folder))
    monkeypatch.setenv("LJS_PROFILE", app_state.profile_copy(str(tmp_path / "profile")))
    person.reset()
    contacts, threads = [], []
    for cid, name, sent in SENT:
        row = {k: "" for k in schema.CONTACT_COLUMNS}
        row.update({"contact_id": cid, "name": name, "company": "Larkspur Retail",
                    "channel": "connection", "status": "awaiting_reply", "first_contacted": sent,
                    "linkedin_url": "https://www.linkedin.com/in/" + "example-"
                    + cid.replace("_", "-")})
        contacts.append(row)
        threads.append({"contact_id": cid, "date": sent, "direction": "out",
                        "channel": "connection", "scenario": "connection_request",
                        "summary": "Connection request sent", "full_text": "", "subject": ""})
    state.save_contacts(contacts, str(folder / "network_contacts.csv"))
    state.save_threads(threads, str(folder / "network_threads.csv"))
    yield folder
    person.reset()


def _card(folder):
    import app_model
    ctx = app_model.Ctx(TODAY, app_model.parse_time(NOW))
    due = app_model._due(ctx, {})
    (card,) = [d for d in due if d.get("kind") == "withdraw"]
    return card, due, ctx


def test_the_card_names_and_counts_people_and_says_the_ages_it_holds(where):
    card, due, _ctx = _card(where)
    assert len(card["who"]) == len(SENT) == 7
    # Named by people, the rest counted by people: two named, five more.
    assert card["title"] == ("Withdraw your requests to Wren, Cato and 5 more: they have waited "
                             "3 to 27 weeks"), card["title"]
    # Each request keeps its own withdraw day; the card is due today, never 168 days late.
    assert [w["on"] for w in card["who"]][:2] == ["2026-06-24", "2026-06-24"]
    assert card["due"] == TODAY.isoformat() and card["overdue_days"] == 0, card
    # A chore after what is owed to someone, never before it.
    assert due.index(card) == len([d for d in due if d.get("kind") not in ("withdraw", "hidden")])


def test_to_do_the_brief_and_the_due_list_say_one_count(where):
    import brief
    import open_actions
    card, _due, ctx = _card(where)
    items = open_actions.due_items(state.load_contacts(), state.load_threads(), [], TODAY)
    assert len(open_actions.to_withdraw(items)) == len(card["who"]) == 7
    assert "7 requests to withdraw" in open_actions.render_due(items, TODAY.isoformat())
    said = brief._gather(TODAY, False)["set_aside"]
    assert "7 connection requests nobody accepted: withdraw them on LinkedIn" in said, said


def test_the_linkedin_card_keeps_no_count_of_its_own(where):
    import app_model
    import export
    # A line kept by a download before this change, with the download's own count.
    old = ("Since your last download (2026-10-23): 21 new connections, 6 accepted your request "
           "(Cato Pym), 4 replied (Odile Lowe), and 412 requests sent over 21 days ago still "
           "wait (export.py pending lists them).")
    path = export.record_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"changed": [old], "counts": {"waiting": 412}, "taken_on": "2026-11-11"}, fh)
    got = app_model._linkedin(app_model.Ctx(TODAY, app_model.parse_time(NOW)), {})
    (line,) = got["export"]["changed"]
    assert "412" not in line and "still wait" not in line, line
    assert line.endswith("4 replied (Odile)."), line          # the page says first names
    # A download taken now keeps none, and tells the chat To do's count.
    assert export.waiting_said(old).endswith("4 replied (Odile Lowe).")
    assert export.to_withdraw_count(state.load_contacts(), state.load_threads(), TODAY) == 7
