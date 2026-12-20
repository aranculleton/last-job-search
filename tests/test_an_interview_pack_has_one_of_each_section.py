"""An interview pack holds one title and one of each section, and its one screen only what
can be said, from the newest record.

A person's pack (interview_prep.md) carried its title twice, "Who you're meeting" beside the
tool's "Who you are meeting" and "The day" beside "On the day", a "no story yet: Claude writes
one" to-do on the one screen read before the call, and an answer there that a newer decision
in outcome.md had replaced. A rebuild now folds a section written under another spelling, or
twice, into the tool's own, keeps one title, leaves to-dos off the one screen, and leads a
question with the newest decision on record. Every person and employer is invented; the
candidate is the example person.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network"),
                os.path.dirname(os.path.abspath(__file__))]

import interview_pack as P  # noqa: E402
from test_interview_pack import OUTCOME, _ctx, app  # noqa: E402,F401


def _doc(folder):
    with open(os.path.join(folder, P.LIVING), encoding="utf-8") as fh:
        return fh.read()


def _one_screen(text):
    return text.split("## On one screen\n", 1)[1].split("\n## ", 1)[0]


def test_a_section_written_twice_or_spelt_another_way_is_one_after_a_rebuild(app):  # noqa: F811
    P.write_pack(_ctx())
    text = _doc(app)
    title = text.splitlines()[0]
    assert title.startswith("# Interview prep: ")
    # The pack as the old way left it: its title twice, the meeting section under another
    # spelling and again under its own name, each with a line of the person's.
    text = text.replace(title + "\n", title + "\n\n" + title + "\n", 1)
    text = text.replace("## The format\n", "## Who you're meeting\n\n- Shirin likes the numbers "
                        "first.\n\n## Who you are meeting\n\n- Ask Shirin about the depot "
                        "plan.\n\n## The format\n", 1)
    with open(os.path.join(app, P.LIVING), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    P.write_pack(_ctx())
    got = _doc(app)
    lines = got.splitlines()
    assert lines.count(title) == 1, got[:400]
    for head in ("## Who you are meeting", "## The format", "## On one screen"):
        assert lines.count(head) == 1, head
    assert "## Who you're meeting" not in lines
    meeting = got.split("## Who you are meeting\n", 1)[1].split("\n## ", 1)[0]
    assert "- Shirin likes the numbers first." in meeting
    assert "- Ask Shirin about the depot plan." in meeting
    # Built again, nothing moves.
    P.write_pack(_ctx())
    assert _doc(app) == got


def test_each_spelling_names_its_section():
    assert P.same_section("Who you're meeting") == "Who you are meeting"
    assert P.same_section("Who you\u2019re meeting") == "Who you are meeting"
    assert P.same_section("The day") == "On the day"
    assert P.same_section("Format") == "The format"
    assert P.same_section("My own notes") == ""


def test_the_one_screen_holds_no_to_do(app):  # noqa: F811
    screen = _one_screen(P.pack_markdown(_ctx(), never_say=[]))
    assert "no story yet" not in screen and "Claude writes one" not in screen, screen
    # Still under Likely questions, where the work on it is.
    assert "How did you check the result was right?" in P.pack_markdown(_ctx(), never_say=[])


def test_the_one_screen_follows_the_newest_decision_on_record(app):  # noqa: F811
    decided = OUTCOME + ("\n## Notes\n- 2026-03-01: will say I can start in two months.\n"
                         "- Decided 2026-03-09: say I can start in one month, as agreed with "
                         "my manager.\n")
    with open(os.path.join(app, "outcome.md"), "w", encoding="utf-8") as fh:
        fh.write(decided)
    ctx = _ctx()
    ctx["bank"] = list(ctx["bank"]) + [{"question": "What is your notice period?",
                                        "company": "Fernhill Freight"}]
    item = {"question": "What is your notice period?"}
    assert "one month" in P.decision_for(item["question"], ctx)
    got = P.as_decided(item, {"kind": "say", "short": "notice: two months", "lines": []}, ctx)
    assert got["short"].startswith("as decided: ") and "one month" in got["short"], got
    assert got["lines"][0].startswith("Decided: ") and "outcome.md" in got["lines"][0]
    # A question no decision speaks to is left as it was.
    plain = {"kind": "story", "short": "story: x", "lines": []}
    assert P.as_decided({"question": "Tell me about a hard project."}, plain, ctx) is plain
