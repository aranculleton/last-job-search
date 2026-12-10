"""A round's Format line is read as people write it, and what it says goes where it belongs.

The maintainer's copy, 2026-12-09: a second round in person, five days away, was booked on its
own line ("- [ ] Second round (scheduled 2026-12-14 ...)") and its outcome.md also held a line
"Format: in person, case study and behavioural, 60 min, with <two interviewers>, <street
address>, North entrance, 3rd floor, unit ...". Only a Format line indented under the stage
with a bullet ("  - Format: ...") was read, so the page's round had no format, nobody to meet
and no address, entrance or floor, and asked for each as not known yet. The same interview's
part of the page carried its 64 questions three times (the round's cards, the prep as read,
and the practice), 274KB for one interview.

Every person, employer and place here is invented.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.dirname(os.path.abspath(__file__))]

import interview_pack as P  # noqa: E402
import what_works as W  # noqa: E402

FORMAT = ("in person, case study and behavioural, 60 min, with Ana Rook (Partner) and Kit "
          "Marden (Manager), 14 Example Quay, Leeds LS1 4AB, North entrance, 3rd floor, unit 5")
KIND = "in person, case study and behavioural, 60 min"
WHO = "Ana Rook (Partner) and Kit Marden (Manager)"
ADDRESS = "14 Example Quay, Leeds LS1 4AB"
STAGES = ("# Outcome\n\n## Interview stages reached\n\n"
          "- [x] First round (done 2026-11-25 10:00, 30 min, with the recruiter)\n"
          "- [ ] Second round (scheduled 2026-12-14 13:00 Europe/London)\n")


def _second(text):
    return next(s for s in W.outcome_stages(text, "2026-12-09") if s["label"] == "Second round")


# ------------------------------------------------------------------ read where it is written

@pytest.mark.parametrize("layout", [
    "{stages}  - Format: {f}\n",                                   # as `book` writes it
    "{stages}Format: {f}\n",                                       # no indent, no bullet
    "{stages}- Format: {f}\n",                                     # no indent
    "{stages}  Format: {f}\n",                                     # no bullet
    "{stages}- **Format:** {f}\n",                                 # bold
    "{stages}\n## Second round\n\nFormat: {f}\n",                  # under the round's heading
    "{stages}\n## Notes\n\n- Second round format: {f}\n",          # naming its round
    "{stages}\n## Notes\n\n- 2026-12-02: invited back. Format: {f}\n",   # in a dated note
    "{stages}\n## Notes\n\n- 2026-12-02: invited back.\n- Format: {f}\n",  # under a dated note
], ids=["book", "bare", "bullet", "indented", "bold", "heading", "named", "inline", "dated-note"])
def test_a_format_line_is_read_however_it_is_written(layout):
    text = layout.format(stages=STAGES, f=FORMAT)
    s = _second(text)
    assert s["format"] == FORMAT, s
    # Who and where, from the Format line where the stage's own line says neither.
    assert (s["with"], s["place"], s["minutes"]) == (WHO, ADDRESS, 60)
    # The round held earlier keeps what its own line said, and no format.
    first = W.outcome_stages(text, "2026-12-09")[0]
    assert (first["format"], first["with"]) == ("", "the recruiter")
    # The pack reads the same line.
    assert P.stage_format(text, "Second round") == FORMAT
    # Nothing reads the Format line as a round of its own.
    assert [x["label"] for x in W.outcome_stages(text, "2026-12-09")] == ["First round",
                                                                         "Second round"]


@pytest.mark.parametrize("layout", [
    # Under no round and on no day: it may be the first round's, so it is not the second's.
    "{stages}\n## Notes\n\n- Format: {f}\n",
    # Something else's format.
    "{stages}CV format: PDF\n",
    # Under the first round's own heading.
    "{stages}\n## First round\n\n- Format: {f}\n",
    # Written before the first round was held.
    "{stages}\n## Notes\n\n- 2026-11-20: booked the first round.\n- Format: {f}\n",
], ids=["undated", "not-a-round", "first-rounds-heading", "before-the-first"])
def test_a_format_line_that_may_be_another_rounds_is_never_taken_for_this_one(layout):
    s = _second(layout.format(stages=STAGES, f=FORMAT))
    assert (s["format"], s["with"], s["place"]) == ("", "", "")


def test_a_stages_own_who_and_place_stay_over_the_format_lines():
    text = STAGES.replace("Europe/London)", "Europe/London, on Teams, with the hiring manager)") \
        + "Format: " + FORMAT + "\n"
    s = _second(text)
    assert (s["with"], s["place"]) == ("the hiring manager", "Teams")


def test_a_format_line_is_split_into_what_who_and_where():
    assert W.format_parts(FORMAT) == {"kind": KIND, "with": WHO, "address": ADDRESS,
                                      "entrance": "North entrance", "floor": "3rd floor, unit 5",
                                      "minutes": 60}
    # Words that say only what the round is stay whole.
    assert W.format_parts("Twenty minutes on the phone")["kind"] == "Twenty minutes on the phone"
    assert W.format_parts("In person at their Leeds office")["address"] == ""
    got = W.format_parts("in person at 9 Example Quay, with Ana Rook, Head of Talent, case "
                         "interview, ask for Ana at reception")
    assert (got["kind"], got["with"], got["address"], got["entrance"]) == (
        "in person, case interview", "Ana Rook, Head of Talent", "9 Example Quay",
        "ask for Ana at reception")
    assert W.format_parts("video, 45 minutes, with the hiring manager")["minutes"] == 45


def test_booking_a_format_replaces_one_written_by_hand():
    text = STAGES + "- Format: video, 30 min\n\n## Notes\n"
    new = P._put_format(text, "Second round", KIND)
    assert P.stage_format(new, "Second round") == KIND and new.count("Format:") == 1
    assert new.endswith("\n\n## Notes\n")


# ------------------------------------------------------------------ the round on the page

ROUND = ("- [ ] Panel interview (scheduled 2026-10-28)\n"
         "Format: " + FORMAT + "\n")


@pytest.fixture(scope="module")
def model(tmp_path_factory):
    import app_state
    tmp = tmp_path_factory.mktemp("format")
    state = app_state.small(str(tmp / "s"))
    outcome = os.path.join(state, "documents", "applications",
                           "thornbury_bank_risk_analyst_thornbury", "outcome.md")
    with open(outcome, encoding="utf-8") as fh:
        text = fh.read()
    booked = "- [ ] Panel interview (scheduled 2026-10-28, with the head of risk)\n"
    assert booked in text
    with open(outcome, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text.replace(booked, ROUND))
    env = dict(os.environ, LJS_PROFILE=app_state.EXAMPLE, LJS_STATE=state, LJS_COPY="private")
    env.pop("CLAUDE_CODE_REMOTE", None)
    out = tmp / "model.json"
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "app.py"), "model", "--now",
                    app_state.NOW, "--out", str(out)], env=env, check=True, capture_output=True)
    return json.loads(out.read_text(encoding="utf-8"))


def _thornbury(model):
    return next(i for i in model["interviews"] if i["company"] == "Thornbury Bank")


def test_the_round_on_the_page_has_its_format_who_it_meets_and_where(model):
    item = _thornbury(model)
    rnd = item["round"]
    assert rnd["format"] == KIND
    assert item["format"]["text"] == KIND           # the card's word for it
    # Who: first names and titles only, as everywhere on the page.
    assert item["with"] == "Ana (Partner) and Kit (Manager)"
    assert [(w["name"], w["role"]) for w in rnd["who"]] == [("Ana", "Partner"),
                                                            ("Kit", "Manager")]
    assert "Rook" not in json.dumps(item) and "Marden" not in json.dumps(item)
    # In person, the day carries what the record says, still to be confirmed by the person.
    assert rnd["in_person"] is True
    day = rnd["logistics"]
    assert (day["address"], day["entrance"], day["floor"]) == (ADDRESS, "North entrance",
                                                               "3rd floor, unit 5")
    assert day["confirmed"] is False and rnd["readiness"]["logistics_confirmed"] is False


def test_an_interview_carries_its_questions_answers_once(model):
    item = _thornbury(model)
    asked = [q["question"] for q in item["prep_read"]["questions"]]
    assert asked == ["Tell me about a forecast you built", "How do you check your data"]
    # The practice asks the same questions, by their words alone: their answers and
    # follow-ups are the prep's, and the round's cards.
    assert item["practice"]["questions"] == [{"question": q} for q in asked]
    assert set(item["practice"]) >= {"questions", "reworked", "bands", "min_quote_words"}
