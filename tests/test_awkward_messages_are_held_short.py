"""A thank-you after an interview and a withdrawal are held short, unless the person says otherwise.

Drafts for awkward moments came out too long again and again (issue 371): a thank-you after an
interview should be two or three lines, and a withdrawal or an apology one short apology at
most, with no self-criticism or detail. The draft check holds each to a default cap by its kind
(`thank_you`, `withdrawal`); a draft that pulls out of a process is checked as a withdrawal
whatever kind it was handed in as; and the person's own length or rule for it wins. Every
person here is invented.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "network"))

import compose  # noqa: E402
import followup_drafts  # noqa: E402
import learned  # noqa: E402

SHORT_THANKS = ("Hi Robin,\n\nThank you for your time today. I enjoyed hearing about the pricing "
                "work and look forward to hearing from you.\n\nBest,\nMorgan")
LONG_THANKS = ("Hi Robin,\n\nThank you for your time today. I enjoyed hearing about the pricing "
               "work. The question on drift stayed with me. I have thought more about it since. "
               "Looking forward to hearing from you.\n\nBest,\nMorgan")
SHORT_OUT = ("Hi Robin,\n\nI have decided to withdraw my application. Sorry for the late notice, "
             "and thank you for your time.\n\nBest,\nMorgan")
LONG_OUT = ("Hi Robin,\n\nI am sorry, but I have decided to withdraw my application. I am so "
            "sorry, I should have told you sooner and I feel terrible.\n\nBest,\nMorgan")


def _rules(text, kind):
    return [v.rule for v in compose.validate(text, kind, name="Robin Reed")]


def test_a_thank_you_is_three_lines_at_most():
    assert "too_many_lines" not in _rules(SHORT_THANKS, "thank_you")
    assert "too_many_lines" in _rules(LONG_THANKS, "thank_you")


def test_a_withdrawal_holds_one_short_apology_and_no_blame():
    assert _rules(SHORT_OUT, "withdrawal") == []
    got = _rules(LONG_OUT, "withdrawal")
    assert "more_than_one_apology" in got and "self_criticism" in got


def test_a_withdrawal_handed_in_as_another_kind_is_still_held_short():
    res = followup_drafts.check([{"id": "app:sam", "text": LONG_OUT, "kind": "message"}], [], [],
                                "2026-10-25")[0]
    assert res["kind"] == "withdrawal"
    assert any(f.startswith("more_than_one_apology") for f in res["findings"])


def test_the_persons_own_rules_win(monkeypatch):
    # Their own length for a thank-you replaces the sentence count.
    monkeypatch.setattr(learned, "length", lambda kind, reader="any": 60 if kind == "thank_you"
                        else None)
    assert "too_many_lines" not in _rules(LONG_THANKS, "thank_you")
    monkeypatch.setattr(learned, "length", lambda kind, reader="any": 12 if kind == "thank_you"
                        else None)
    assert "too_many_lines" in _rules(SHORT_THANKS, "thank_you")
    # A rule they said that outranks the check lifts it.
    monkeypatch.setattr(learned, "length", lambda kind, reader="any": None)
    monkeypatch.setattr(compose, "_overrides", lambda: {"too_many_lines", "self_criticism"})
    got = _rules(LONG_OUT, "withdrawal")
    assert "self_criticism" not in got and "more_than_one_apology" in got
    assert "too_many_lines" not in _rules(LONG_THANKS, "thank_you")


def test_the_page_s_thank_you_is_checked_as_one():
    with open(os.path.join(ROOT, "tools", "network", "reply.py"), encoding="utf-8") as fh:
        src = fh.read()
    assert '_work_kind(a.dump, a.work) == "thank_you"' in src
    with open(os.path.join(ROOT, ".claude", "commands", "outcome.md"), encoding="utf-8") as fh:
        assert '"kind": "thank_you"' in fh.read()
