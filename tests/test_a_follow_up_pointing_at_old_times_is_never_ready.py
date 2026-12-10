"""A follow-up that points at times proposed weeks ago, or at times it does not name, is
never offered as ready; and every follow-up line of the brief says where its draft stands.

The maintainer's copy, 2026-12-09: the brief offered "If Friday didn't suit, any day this week
or next" as a draft ready 26 days after the Friday was proposed, and "If those times didn't
suit" with no times in it. Read cold, weeks on, neither says which day or which times. The
gate now refuses both (`points_at_old_times`), on the page and in the brief, and the brief
says the saved draft needs a rewrite. The same brief had one line, "nudge due, 20d", with no
word on its draft at all. Invented people and employers.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network")]

import brief  # noqa: E402
import compose  # noqa: E402
import followup_drafts as F  # noqa: E402
import person  # noqa: E402
import state  # noqa: E402

CID = "larkspur_castellan"
TODAY = "2026-12-09"


def _out(date, text):
    return {"contact_id": CID, "date": date, "direction": "out", "channel": "linkedin",
            "scenario": "reply", "summary": "logged", "full_text": text}


THEIRS = {"contact_id": CID, "date": "2026-11-10", "direction": "in", "channel": "linkedin",
          "scenario": "chat_offered", "summary": "logged",
          "full_text": "Hi, happy to have a quick chat about the planning team."}
PROPOSED = _out("2026-11-13", "Thanks Juno! Would Friday at 2pm suit for twenty minutes?")


def _rules(text, thread, today=TODAY):
    return [v.rule for v in compose.old_times_findings(text, thread, today)]


def test_a_named_day_weeks_old_is_refused_and_a_fresh_one_is_not():
    friday = "Hi Juno, if Friday didn't suit, any day this week or next works for a short call."
    assert _rules(friday, [THEIRS, PROPOSED]) == ["points_at_old_times"]
    # A week on, the Friday is the one they just saw: fine.
    assert _rules(friday, [THEIRS, PROPOSED], "2026-11-21") == []
    # They spoke last: nothing of ours is being followed up.
    assert _rules(friday, [PROPOSED, dict(THEIRS, date="2026-11-20")]) == []


def test_those_times_with_no_times_in_it_is_refused():
    those = "Hi Juno, if those times didn't suit, happy to work around your week."
    assert _rules(those, [THEIRS, PROPOSED], "2026-11-21") == ["points_at_old_times"]
    named = ("Hi Juno, if those times didn't suit, would Tuesday at 3pm or Thursday at 10am "
             "work instead?")
    assert _rules(named, [THEIRS, PROPOSED], "2026-11-21") == []
    assert _rules("Hi Juno, would Tuesday at 3pm work for a short call?",
                  [THEIRS, PROPOSED]) == []


def _contact(**kw):
    row = {"contact_id": CID, "name": "Juno Castellan", "company": "Larkspur Retail",
           "title": "Planning Manager", "channel": "linkedin", "status": "awaiting_reply",
           "next_action": "", "next_action_due": "", "notes": ""}
    row.update(kw)
    return row


def _item():
    return {"half": "contact", "kind": "nudge", "contact_id": CID, "id": CID,
            "name": "Juno Castellan (Larkspur Retail)", "status": "awaiting_reply",
            "since": "2026-11-13", "late": 20, "held": [], "quiet": False, "old": False,
            "text": "", "what": "", "key": "larkspur retail"}


def test_the_saved_nudge_is_a_draft_to_rewrite_never_ready(tmp_path, monkeypatch):
    monkeypatch.setenv("LJS_STATE", str(tmp_path))
    threads = [THEIRS, PROPOSED]
    state.save_threads(threads, person.state("network_threads.csv"))
    card = tmp_path / "documents" / "network" / CID
    card.mkdir(parents=True)
    (card / "draft.md").write_text("Hi Juno, if Friday didn't suit, any day this week or next "
                                   "works for a short call.\n", encoding="utf-8")
    item = _item()
    item["draft"] = F.draft(item, {CID: _contact()}, {CID: threads}, (), {}, [], today=TODAY)
    d = item["draft"]
    assert d["status"] == "write" and d["source"] == "stored", d
    assert any(f.startswith("points_at_old_times") for f in d["findings"]), d
    line = brief._owed_line(item)["text"]
    assert line.endswith("nudge due, 20d; draft to rewrite"), line


def test_every_nudge_line_says_where_its_draft_stands():
    tracker = [{"company": "Larkspur Retail", "role": "Planning Analyst", "status": "interview",
                "date": "2026-11-20", "notes": ""}]
    item = _item()
    item["draft"] = F.draft(item, {CID: _contact()}, {CID: [THEIRS, PROPOSED]}, tracker, {}, [],
                            today=TODAY)
    assert item["draft"]["status"] == "none", item["draft"]
    line = brief._owed_line(item)["text"]
    assert line == "Juno Castellan (Larkspur Retail): nudge due, 20d; held while your process " \
                   "there runs", line
    # An action has no draft and needs none said: its own words say what to do.
    action = {"half": "contact", "kind": "action_due", "name": "Juno Castellan", "late": 2,
              "draft": F._new("none", why="Send the deck")}
    assert brief._owed_line(action)["text"] == "Juno Castellan: your date, 2d"
