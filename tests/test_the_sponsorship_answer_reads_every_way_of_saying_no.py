"""The sponsorship answer is No wherever the profile says no, in any of the ways people write it.

The answer sheet read only the exact words "no sponsorship required" as no. "No sponsorship
is required.", "No visa sponsorship required." and "Sponsorship required: No" each hold
"sponsorship ... required", so the sheet answered Yes to the question an employer's form
filters on first (the maintainer's computer chat, 2026-12-09). The negatives are read first
now, and a profile that says it both ways is refused rather than guessed. The example person
stands in; the edits are invented.
"""
from __future__ import annotations

import importlib
import os
import shutil
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import person  # noqa: E402
import screening_answers  # noqa: E402

QUESTION = "Will you now or in the future require visa sponsorship?"


@pytest.fixture
def profile(tmp_path, monkeypatch):
    p = tmp_path / "profile"
    shutil.copytree(os.path.join(ROOT, "profile.example"), p,
                    ignore=shutil.ignore_patterns("__pycache__", "state"))
    monkeypatch.setenv("LJS_PROFILE", str(p))
    person.reset()
    importlib.reload(screening_answers)
    yield p
    monkeypatch.undo()
    person.reset()
    importlib.reload(screening_answers)


def _say(profile, words):
    """The example person's two sponsorship sentences, written `words` instead."""
    for name in ("CLAUDE.md", "01-candidate-profile.md"):
        path = profile / name
        text = path.read_text(encoding="utf-8")
        assert "No sponsorship required" in text, name
        path.write_text(text.replace("No sponsorship required", words), encoding="utf-8")


def _answer():
    return dict((q, a) for q, a, _n in screening_answers.answers())[QUESTION]


@pytest.mark.parametrize("words", [
    "No sponsorship is required",
    "No visa sponsorship required",
    "Sponsorship required: No",
    "Does not require visa sponsorship",
    "Sponsorship is not required",
])
def test_each_way_of_saying_no_answers_no(profile, words):
    _say(profile, words)
    assert screening_answers.requires_sponsorship() is False
    assert _answer() == "No"


@pytest.mark.parametrize("words", ["Sponsorship required: No", "No sponsorship is required"])
def test_the_consistency_check_reads_the_same_no(profile, words):
    """tools/profile_consistency.py holds every other sentence against this position: the
    no it now reads must not be named as a yes there."""
    import profile_consistency
    _say(profile, words)
    assert profile_consistency.findings() == []
    path = profile / "CLAUDE.md"
    path.write_text(path.read_text(encoding="utf-8")
                    + "\n- I will need sponsorship after next year.\n", encoding="utf-8")
    assert [f["fact"] for f in profile_consistency.findings()] == ["sponsorship"]


def test_a_table_row_answering_no_answers_no(profile):
    _say(profile, "Settled")
    path = profile / "01-candidate-profile.md"
    path.write_text(path.read_text(encoding="utf-8") + "\n| **Sponsorship required** | **No** |\n",
                    encoding="utf-8")
    assert _answer() == "No"


def test_a_yes_still_answers_yes(profile):
    _say(profile, "Sponsorship required")
    assert screening_answers.requires_sponsorship() is True
    assert _answer() == "Yes"


def test_two_answers_are_refused_never_guessed(profile):
    path = profile / "CLAUDE.md"
    path.write_text(path.read_text(encoding="utf-8")
                    + "\n- Sponsorship required: Yes\n", encoding="utf-8")
    with pytest.raises(screening_answers.MissingFact, match="both"):
        screening_answers.requires_sponsorship()


def test_a_no_stands_over_a_yes_said_in_passing(profile):
    """Refused for "both", a profile that says no plainly and mentions roles that require
    sponsorship got no answer at all (the maintainer's copy, rehearsed 2026-12-10)."""
    path = profile / "CLAUDE.md"
    path.write_text(path.read_text(encoding="utf-8")
                    + "\n- Skip roles that require sponsorship; sponsorship will be required "
                      "by some employers.\n", encoding="utf-8")
    assert screening_answers.requires_sponsorship() is False


def test_a_question_quoted_in_the_profile_is_not_a_yes(profile):
    path = profile / "CLAUDE.md"
    path.write_text(path.read_text(encoding="utf-8")
                    + '\n- Forms ask "Is sponsorship required?" and it gets a plain no.\n'
                    + "- Is sponsorship required? Not for this person.\n", encoding="utf-8")
    assert screening_answers.requires_sponsorship() is False
