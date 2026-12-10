"""An answer added to an application's form stays there until it is answered again.

Two ways one was lost (the maintainer's computer chat, 2026-12-09). tools/form_answers.py found
an earlier answer by the start of its question, so answering "...in Canada?" replaced the
answer to "...in Canada? (Yes/No)". And tools/screening_answers.py wrote the whole sheet
again, which tools/record_drafts.py does for every draft and redraft, so every answer added to
the form was wiped. Every employer and answer here is invented.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import app_model  # noqa: E402
import form_answers  # noqa: E402
import person  # noqa: E402
import record_drafts  # noqa: E402

SHEET = ("# Screening answers\n\n"
         "### Are you legally entitled to work in Canada? (Yes/No)\n\n**Yes**\n\nA note.\n\n"
         "### What are your salary expectations?  **(decide per application)**\n\n**60,000**\n\n"
         "---\n\nAnswers given on a portal.\n")


def _sheet(folder):
    with open(os.path.join(folder, "screening_answers.md"), encoding="utf-8") as fh:
        return fh.read()


def test_a_question_that_starts_like_another_is_its_own(tmp_path):
    folder = str(tmp_path / "app")
    os.makedirs(folder)
    with open(os.path.join(folder, "screening_answers.md"), "w", encoding="utf-8") as fh:
        fh.write(SHEET)
    form_answers.add(folder, "Are you legally entitled to work in Canada?",
                     "Yes, as a permanent resident.")
    got = {x["q"]: x["a"] for x in app_model._screening(folder)}
    assert got["Are you legally entitled to work in Canada? (Yes/No)"] == "Yes"
    assert got["Are you legally entitled to work in Canada?"] == "Yes, as a permanent resident."
    # The same whole question answered again still replaces its answer, the flag and all.
    form_answers.add(folder, "What are your salary expectations?", "62,000 to 66,000")
    got = app_model._screening(folder)
    assert [x["a"] for x in got if x["q"] == "What are your salary expectations?"] \
        == ["62,000 to 66,000"]


def test_a_redraft_keeps_the_answers_added_to_the_form(tmp_path, monkeypatch):
    """On the real path: record_drafts writes the sheet for a draft, an answer is added to
    the form, and the redraft writes the sheet again."""
    monkeypatch.setenv("LJS_STATE", str(tmp_path))
    draft = {"company": "Northgate Bank", "role": "Data Analyst", "abbr": "NorthgateBank"}
    slug = record_drafts.screening(draft)
    assert "FAILED" not in slug, slug
    folder = person.state("documents", "applications", slug)
    first = _sheet(folder)
    form_answers.add(folder, "Why Northgate Bank?", "Its lending team answers to the data.")
    form_answers.add(folder, "A time you used SQL?", "I built the weekly stock report in SQL.",
                     draft=True)
    assert record_drafts.screening(draft) == slug
    again = _sheet(folder)
    got = {x["q"]: x for x in app_model._screening(folder)}
    assert got["Why Northgate Bank?"]["a"] == "Its lending team answers to the data."
    assert got["A time you used SQL?"]["why"].startswith("A draft for you to confirm")
    # The sheet's own answers are written once each, and its closing note stays last.
    assert again.startswith(first.split("\n---\n")[0])
    assert again.count("### Will you now or in the future require visa sponsorship?") == 1
    assert again.rstrip().endswith("the first.")
    # Written a third time, nothing doubles.
    assert record_drafts.screening(draft) == slug
    assert _sheet(folder) == again
