"""A follow-up still holding a gap ("Hi [name], ...") is never ready to send.

The maintainer's copy, 2026-12-09: the owed list said "Overdue, applications (11, 11 ready to
send)" while every one of the eleven opened "Hi [name]," (a recipient on file, an address,
with no name to greet), and the brief, through the gate, called the same eleven drafts to
write. A text with a placeholder in it is drafted, not ready: the owed list counts it so, and
the brief agrees. Invented employers and people.
"""
from __future__ import annotations

import datetime as dt
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network")]

import brief  # noqa: E402
import followup_drafts  # noqa: E402
import open_actions  # noqa: E402

TODAY = dt.date(2026, 12, 9)


def _row(contact_person):
    return {"company": "Larkspur Retail", "role": "Demand Planning Analyst", "status": "applied",
            "date": "2026-11-02", "contact_person": contact_person, "notes": "", "cv_file": ""}


def _apps(tracker):
    items = open_actions.due_items([], [], tracker, TODAY)
    return [i for i in items if i["half"] == "application" and i.get("kind") != "interview"]


def test_an_address_with_no_name_is_drafted_not_ready():
    apps = _apps([_row("careers@example.com")])
    assert len(apps) == 1 and apps[0]["text"].startswith("Hi [name],"), apps
    assert not apps[0]["ready"] and apps[0]["drafted"]
    head = open_actions.render_due(apps, TODAY).splitlines()
    assert head[2].startswith("Overdue, applications (1, 0 ready to send)"), head[2]
    # It has somebody to go to: not counted among the follow-ups with no recipient.
    assert "0 application follow-ups with no recipient" in head[0], head[0]
    # The brief reads it the same way: drafted, never "draft ready".
    got = followup_drafts.drafts(apps, [], [], [_row("careers@example.com")],
                                 TODAY.isoformat())
    assert got[0]["draft"]["status"] not in ("ready", "check"), got[0]["draft"]
    assert "draft ready" not in brief._owed_line(got[0])["text"]


def test_a_named_recipient_is_ready_to_send():
    apps = _apps([_row("Ana Rook")])
    assert len(apps) == 1 and apps[0]["text"].startswith("Hi Ana,"), apps
    assert apps[0]["ready"]
    head = open_actions.render_due(apps, TODAY).splitlines()
    assert head[2].startswith("Overdue, applications (1, 1 ready to send)"), head[2]


def test_each_way_of_leaving_a_gap_is_read_as_one():
    for gap in ("Hi [name], thanks.", "Hi <name>, thanks.", "Hi {name}, thanks."):
        assert open_actions._unfilled(gap), gap
    assert not open_actions._unfilled("Hi Ana, thanks for the note.")
