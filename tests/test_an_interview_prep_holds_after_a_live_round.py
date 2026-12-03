"""Interview prep holds what live rounds found: a hand-built pack, an in-person case study, a
debrief, the record read in date order, and one command from an edited prep to the page.

Issue 369 items 10 to 12, issue 371 items 8 and 9, and a report filed from a copy ("Interview
prep rebuild damages hand-built pack and misreads case-study round"). Every person, employer
and answer here is invented: the example person, and the made-up application
`tests/test_interview_pack.py` builds.
"""
from __future__ import annotations

import re
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.dirname(os.path.abspath(__file__))]

import interview_live as L  # noqa: E402
import interview_pack as P  # noqa: E402
from test_interview_pack import COMPANY, ROLE, _ctx, app as app_fixture  # noqa: E402,F401


HAND_BUILT = """# Interview prep: %s at %s

Round 2: case study and behavioural, in person, with Jane Doe and Shirin Example.

## On one screen

**What they are assessing:** how you structure an unfamiliar operations problem out loud.

**Likely questions, and what to answer with**
1. How would you cut late deliveries at one depot? -> the cross-dock forecast
2. Tell me about a time a model you built was wrong. -> the stock-out post-mortem

## Your answers

### How would you cut late deliveries at one depot?

I'd start by splitting late deliveries by cause, because the fix for a loading delay is not the fix for a routing one.
""" % (ROLE, COMPANY)


# ---------------------------------------------------------------- copy report (a)

@pytest.mark.usefixtures("app_fixture")
def test_a_rebuild_over_a_hand_built_pack_keeps_it_whole():
    ctx = _ctx()
    path = P.write_pack(ctx)  # an earlier build left its record beside the document
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(HAND_BUILT)  # then the pack was rewritten by hand
    with pytest.raises(P.WouldLose) as got:
        P.write_pack(_ctx())
    assert "by hand" in str(got.value)
    with open(path, encoding="utf-8") as fh:
        assert fh.read() == HAND_BUILT


@pytest.mark.usefixtures("app_fixture")
def test_a_rebuild_over_the_tools_own_pack_with_edits_still_merges():
    ctx = _ctx()
    path = P.write_pack(ctx)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text.rstrip("\n") + "\n\n## My own notes\n\nAsk about the depot visit.\n")
    P.write_pack(_ctx())
    with open(path, encoding="utf-8") as fh:
        again = fh.read()
    assert again.count("# Interview prep: ") == 1 and "Ask about the depot visit." in again


# ---------------------------------------------------------------- copy report (b)

@pytest.mark.parametrize("said,shape", [
    ("Round 2: in-person case study and behavioural interview", "combined:case+behaviour"),
    ("Case study, in person at their office", "case_only"),
    ("Case study: take-home, presented back to the team", "take_home"),
])
@pytest.mark.usefixtures("app_fixture")
def test_a_case_study_worked_in_the_room_is_a_case_not_a_take_home(said, shape):
    ctx = _ctx(stage=said)
    ctx["living"] = ""
    assert L.shape_of(ctx)[0] == shape


# ---------------------------------------------------------------- copy report (c)

MOVES = {"question": "Walk me through your career moves", "use_for": ["why did you leave"],
         "alternatives": ["Walk me through your career moves", "Why did you leave each job?"],
         "answer": "Each move took me closer to the work I wanted.", "source": "profile/answers.md",
         "suits": (), "not_for": (), "fill_in": ""}


def _note_in_outcome(folder, line):
    path = os.path.join(folder, "outcome.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text.rstrip("\n") + "\n\n## Notes\n\n" + line + "\n")


# ---------------------------------------------------------------- copy report (d)

def test_the_pay_in_the_private_notes_is_the_range_they_stated(app_fixture):  # noqa: F811
    _note_in_outcome(app_fixture, "- 2026-03-03: The recruiter said the range is £50k to £56k.")
    ctx = _ctx()
    theirs = P.their_range(ctx)
    assert (theirs["low"], theirs["high"]) == (50000, 56000)
    _one, lines = P.money(ctx)
    assert any(ln.startswith("- Their range, as they said it:") for ln in lines)
    from test_an_interview_has_a_live_prep import _fill
    doc = _fill(L.build(ctx))
    assert not [w for w in L.grounding(doc, ctx) if "pay figure" in w[1]]
    # A range neither the recruiter nor the profile said is refused.
    doc["private"]["pay"] = "Say 65,000 to 72,000, and keep your lowest figure to yourself."
    found = [w for w in L.grounding(doc, ctx) if "pay figure" in w[1]]
    assert found and "65,000" in found[0][1]


# ---------------------------------------------------------------- issue 369, item 10

HAND_NOTES = """# My notes for the Fernhill interview

- [x] Phone screen
- [x] Technical interview (went fine)

If they ask about salary, say £70k to £80k.
"""


def test_a_prep_written_by_hand_is_read_against_its_record(app_fixture):  # noqa: F811
    import app
    import app_model
    path = os.path.join(app_fixture, P.LIVING)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(HAND_NOTES)
    assert P.hand_written(app_fixture)
    found = [why for _w, why in P.record_checks(app_fixture)]
    assert any("Technical interview was held" in w for w in found), found
    assert not any("Phone screen" in w for w in found), found
    assert any("Shirin Example" in w for w in found), found
    assert any("70,000" in w for w in found), found
    # The prep check holds them too, so a chat cannot call the prep ready over them.
    assert {w for w in found} <= {why for _q, why in P.check(path)}
    # The page says plainly there is no read-aloud prep, and counts what disagrees.
    got = app_model._hand_prep(app_fixture, HAND_NOTES, [])
    assert got["live_none"] is True and len(got["prep_checks"]) == len(found)
    said = app.live_behind_lines({"interviews": [dict(got, company=COMPANY, role=ROLE)]})
    assert said and "written by hand" in said[0] and "interview_pack.py live" in said[0]


@pytest.mark.usefixtures("app_fixture")
def test_a_prep_the_tool_built_is_not_hand_written():
    ctx = _ctx()
    path = P.write_pack(ctx)
    assert not P.hand_written(os.path.dirname(path))
    assert app_model_hand(os.path.dirname(path)) == {}


def app_model_hand(folder):
    import app_model
    with open(os.path.join(folder, P.LIVING), encoding="utf-8") as fh:
        return app_model._hand_prep(folder, fh.read(), [])


# ---------------------------------------------------------------- issue 369, item 11

def test_a_time_with_no_zone_for_a_round_in_another_city_is_asked_never_read_in_home_time(
        app_fixture, capsys):  # noqa: F811
    import open_actions
    import what_works
    # Booked with no zone for a round held in Chicago: refused, with the question to ask.
    assert P.main(["book", COMPANY, "--role", ROLE, "--stage", "Final round", "--date",
                   "2026-03-20", "--time", "10:00", "--format",
                   "In person at their Chicago office", "--today", "2026-03-11"]) != 0
    said = capsys.readouterr()
    assert "America/Chicago" in said.out + said.err and "--zone" in said.out + said.err
    with open(os.path.join(app_fixture, "outcome.md"), encoding="utf-8") as fh:
        assert "2026-03-20" not in fh.read()
    # With its zone it is booked; a round at home needs none.
    assert P.main(["book", COMPANY, "--role", ROLE, "--stage", "Final round", "--date",
                   "2026-03-20", "--time", "10:00", "--zone", "America/Chicago", "--format",
                   "In person at their Chicago office", "--today", "2026-03-11"]) == 0
    assert P.main(["book", COMPANY, "--role", ROLE, "--stage", "Technical interview", "--date",
                   "2026-03-14", "--time", "10:00", "--format", "In person in Manchester",
                   "--today", "2026-03-11"]) == 0
    # A record written that way by hand: the readers give the day alone and say why.
    stage = {"label": "Final round", "time": "10:00", "zone": "", "place": "",
             "format": "In person at their Chicago office", "date": "2026-03-20"}
    assert what_works.zone_unsure(stage, "Europe/London") == "America/Chicago"
    assert what_works.zone_unsure(dict(stage, zone="America/Chicago"), "Europe/London") == ""
    assert what_works.zone_unsure(dict(stage, format="Video call"), "Europe/London") == ""
    got = what_works.outcome_stages("## Interview stages reached\n\n- [ ] Final round "
                                    "(scheduled 2026-03-20 10:00)\n  - Format: In person at "
                                    "their Chicago office\n")
    assert got[0]["format"] == "In person at their Chicago office"
    assert what_works.zone_unsure(got[0], "Europe/London") == "America/Chicago"
    # A zone word nobody can place is not read as the person's own zone either.
    assert open_actions._stage_zone("IST") == ""
    assert open_actions._stage_zone("") == "Europe/London"
    assert open_actions._stage_zone("Toronto time") == "America/Toronto"
    import app
    said = app.live_behind_lines({"interviews": [{"company": COMPANY, "role": ROLE,
                                                  "next_stage": "Final round",
                                                  "zone_unsure": "America/Chicago"}]})
    assert said and "--zone" in said[0] and "day alone" in said[0]


# ---------------------------------------------------------------- issue 369, item 12

RECORD = """# Outcome: Acme Ops - Operations Analyst

**Status:** in_progress

## Interview stages reached
- [x] Phone screen (2026-03-02)
- [ ] Technical interview (scheduled 2026-03-14, with Jane Doe)

## Notes
- 2026-03-05: Jane Doe pushed on how the forecast was validated.
- 2026-03-01: Technical interview booked with the day still to choose.
- 2026-03-03: Jane Doe asked about stock-outs in the first call.
"""


def test_the_record_is_read_in_date_order_and_settled_notes_retire():
    got = [ln for _h, ln in P._record(RECORD)]
    # The day still to choose is settled: the round has its day now.
    assert not any("day still to choose" in ln for ln in got), got
    assert [ln[:10] for ln in got] == ["2026-03-03", "2026-03-05"]
    # "Last time" quotes the newest first, whatever order the lines were written in.
    assert P.record_newest(RECORD)[0][1].startswith("2026-03-05")
    assert P.settled_note("Technical interview booked with the day still to choose.",
                          [{"label": "Technical interview", "date": "", "done": False}]) is False


@pytest.mark.usefixtures("app_fixture")
def test_every_method_on_the_resume_gets_a_follow_up_in_the_live_prep():
    import person
    rel = "cv/Morgan_Ellis_CV_Fernhill.tex"
    path = person.state(*rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\\item Rebuilt the weekly forecast with exponential smoothing and "
                 "XGBoost, cutting error from 22\\% to 14\\%.\n")
    ctx = _ctx()
    assert P.resume_methods(ctx) == ["exponential smoothing", "XGBoost"]
    doc = L.build(ctx)
    asked = [f["q"] for q in doc["questions"] for f in q["follow"]] + \
        [f["q"] for p in doc["parts"] for f in p.get("follow") or []]
    for method in ("exponential smoothing", "XGBoost"):
        assert any(method in a for a in asked), asked
    assert not [w for w in L.problems(doc, ctx) if w[0] == "the resume"]
    # Taken out by a chat's own words, the check asks for it back.
    for q in doc["questions"]:
        q["follow"] = [f for f in q["follow"] if "XGBoost" not in f["q"]]
    found = [w for w in L.problems(doc, ctx) if w[0] == "the resume"]
    assert found and "XGBoost" in found[0][1]


# ---------------------------------------------------------------- issue 371, item 8

def test_a_debrief_is_kept_read_honestly_and_feeds_the_next_round(app_fixture, capsys):  # noqa: F811
    import what_works
    assert P.main(["debrief", COMPANY, "--role", ROLE, "--stage", "Technical interview",
                   "--minutes", "40", "--ended", "they explained the next steps and timeline",
                   "--asked", "Shirin", "How did you validate the forecast?", "yes", "",
                   "--asked", "Shirin", "How would you handle a new depot with no history?",
                   "no", "had no analogue method ready", "--today", "2026-03-14"]) == 0
    said = capsys.readouterr().out
    assert "honest read:" in said and "pack" in said
    bank = [r for r in what_works.bank() if r.get("company") == COMPANY]
    assert {r["landed"] for r in bank} == {"yes", "no"}
    with open(os.path.join(app_fixture, "outcome.md"), encoding="utf-8") as fh:
        text = fh.read()
    assert "- [x] Technical interview" in text
    assert "2026-03-14: Technical interview debrief; ran 40 minutes" in text
    # The next round's pack leads with what did not land.
    ctx = _ctx(stage="Final round", today="2026-03-15")
    ctx["bank"] = what_works.bank()
    first = P.likely_questions(ctx)[0]["question"]
    assert "new depot" in first, first
    # The read is never better than the signs.
    read, _why = P.read_of([("a", "q", "no", ""), ("a", "q", "no", "")], 20, 60,
                           "it was cut short")
    assert read.startswith("Below even")
    read, _why = P.read_of([("a", "q", "yes", "")], 60, 60, "we talked about next steps")
    assert read.startswith("A good chance")


# ---------------------------------------------------------------- issue 371, item 9

@pytest.mark.usefixtures("app_fixture")
def test_a_prep_edit_is_one_command_from_the_file_to_the_page(capsys):
    from test_an_interview_has_a_live_prep import _fill
    ctx = _ctx()
    path = P.write_pack(ctx)
    got = P.refresh(COMPANY, ROLE, today=ctx["today"])
    assert got["live"] == "none" and "live" in got["fix"]
    L.write(ctx, _fill(L.build(ctx)))
    assert P.refresh(COMPANY, ROLE, today=ctx["today"])["live"] == "shown"
    # An answer edited by hand: the live prep is behind it, and the one command says so.
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    head = "## Your answers\n"
    at = text.index(head) + len(head)
    q = re.search(r"^### (.+)$", text[at:], re.M)
    end = at + q.end()
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text[:end] + "\n\nI'd start from the forecast error by site, then the stock "
                 "it ties up." + text[end:])
    got = P.refresh(COMPANY, ROLE, today=ctx["today"])
    assert got["live"] == "behind", got
    # And it draws the page in the same step, from the read already made.
    cmd = P.refresh_view("/tmp/out", "/tmp/dump")
    assert cmd[-4:] == ["view", "/tmp/out", "--dump", "/tmp/dump"]
    assert P.main(["refresh", COMPANY, "--role", ROLE, "--today", ctx["today"]]) == 0
    out = capsys.readouterr().out
    assert "live prep: behind this edit" in out and "app.py view" in out


def test_a_career_moves_answer_never_answers_what_was_left_out():
    assert P._answer_for("What did you leave out, and why?", [MOVES]) is None
    assert P._answer_for("Why did you leave your last job?", [MOVES]) is MOVES
