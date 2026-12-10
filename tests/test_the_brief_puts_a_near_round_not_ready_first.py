"""The brief's Next three leads with a round this week that the person is not ready for.

The maintainer's copy, 2026-12-09: the brief's headline said a round in person on Monday was
0% ready, and its Next three were three replies 27 to 34 days old. Next three chose from what
was owed (a day to choose, a round with no prep at all, a thank-you, replies), and a round
with a prep built but nothing practised was none of those. A booked round within a week that
the person is not ready for now comes first; one they are ready for, or one further off, does
not push anything out.

Every person and employer here is invented; the candidate is the example person.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.dirname(os.path.abspath(__file__))]

import brief  # noqa: E402
import interview_pack as P  # noqa: E402
import interview_round as R  # noqa: E402
from test_interview_pack import ROW, _ctx, app  # noqa: E402,F401

TODAY = dt.date(2026, 12, 9)


def _replies():
    # Three replies owed a month and more, as on the day.
    return [{"kind": "reply", "key": "c%d" % n, "name": name, "what": "reply owed %d days" % days,
             "half": "contact", "draft": {"status": "write"}}
            for n, (name, days) in enumerate((("Ana Rook", 34), ("Juno Castellan", 30),
                                              ("Kit Marden", 27)))]


def _round(day="2026-12-14", score=0, nxt="Go through your 64 answer cards once", company="Larkspur Retail"):
    return {"company": company, "stage": "Second round", "day": day,
            "days": (dt.date.fromisoformat(day) - TODAY).days, "key": company.lower(),
            "ready": {"score": score, "next": nxt}}


def _three(rounds, got=None):
    replies = _replies()
    return brief._next_three((got or []) + replies, {"applications": 3}, replies, [], {}, "", "",
                             True, [], TODAY, rounds=rounds)


def test_a_round_on_monday_not_ready_comes_before_month_old_replies():
    three = _three([_round()])
    assert three[0] == ("Get ready for Larkspur Retail, second round on Mon 14 Dec (0% ready): "
                        "go through your 64 answer cards once.")
    assert [t.split(" to ")[-1] for t in three[1:]] == ["Ana Rook.", "Juno Castellan."]


def test_a_round_ready_for_or_further_off_leaves_next_three_as_it_was():
    plain = _three([])
    assert _three([_round(score=100, nxt=R.READY_NEXT)]) == plain
    assert _three([_round(day="2026-12-17")]) == plain             # eight days on
    assert _three([_round(day="2026-12-08")]) == plain             # held yesterday
    # Two within the week: the nearest first.
    three = _three([_round(day="2026-12-16", company="Kestrel Mutual"), _round()])
    assert three[0].startswith("Get ready for Larkspur Retail") and \
        three[1].startswith("Get ready for Kestrel Mutual")


def test_a_round_with_no_prep_yet_is_said_once():
    no_pack = [{"kind": "interview", "sub": "prep", "key": "larkspur retail",
                "name": "Larkspur Retail (Analyst)", "half": "application",
                "what": "interview in 5 days (Second round, 2026-12-14), no pack yet: "
                        "/interview Larkspur Retail", "draft": {"status": "none"}}]
    three = _three([_round(nxt="Ask Claude to build the prep for this round")], got=no_pack)
    assert three[0].startswith("Get ready for Larkspur Retail") and \
        not any(t.startswith("Prepare for your interview") for t in three)


@pytest.fixture
def mirror(tmp_path, monkeypatch):
    where = tmp_path / "mirror"
    (where / "practice").mkdir(parents=True)
    monkeypatch.setenv("LJS_PAGE_MIRROR", str(where))
    return where


def test_the_brief_itself_leads_next_three_with_the_round(app, mirror, monkeypatch):  # noqa: F811
    P.write_pack(_ctx())
    import csv_store
    import open_actions
    import person
    monkeypatch.setattr(open_actions, "_tracker", lambda path=None: csv_store.tracker(
        person.state("job_search_tracker.csv")))
    day = dt.date(2026, 3, 11)
    (round_,) = R.brief_rounds([dict(ROW)], day, docs=[])
    assert (round_["stage"], round_["day"], round_["days"]) == ("Technical interview",
                                                                "2026-03-14", 3)
    b = brief.gather(day)
    assert b["readiness"] == [round_["line"]]
    assert b["next_three"][0].startswith("Get ready for Fernhill Freight, technical interview "
                                         "on Sat 14 Mar (0% ready): go through your "), \
        json.dumps(b["next_three"])
