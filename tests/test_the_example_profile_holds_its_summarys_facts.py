"""Every fact the example's summary carries is in its source of truth.

profile.example/CLAUDE.md is the summary; 01-candidate-profile.md is the source of truth
for every fact in it (CLAUDE.md, "The person"). The summary named skills, a right-to-work
route, the cities considered, the ways of working and four deal-breakers that 01 never
held, so the example taught the opposite of the rule it shows.
"""
from __future__ import annotations

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACTS = ("pandas", "statsmodels", "EU Settlement Scheme", "Not a British citizen", "Leeds",
         "Liverpool", "Sheffield", "Hybrid", "remote", "Welsh", "Gambling", "tobacco",
         "security clearance", "North West of England")


def _text(name: str) -> str:
    with open(os.path.join(ROOT, "profile.example", name), encoding="utf-8") as fh:
        return " ".join(fh.read().split()).lower()


def test_each_fact_in_the_summary_is_in_the_candidate_profile():
    summary, source = _text("CLAUDE.md"), _text("01-candidate-profile.md")
    for fact in FACTS:
        assert fact.lower() in summary, fact
        assert fact.lower() in source, fact
