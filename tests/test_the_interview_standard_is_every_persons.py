"""Issue 371, item 1: one copy carried "the interview standard" by hand in its own rules after
three days of a live process, and its person still had to keep prompting for it. It is the
app's default now, for every person: written in /interview, which every interview prep reads
(a prep asked on the page runs /interview too), mapped in docs/rule_map.json, and carried into
a coach chat for one round.
"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMAND = ".claude/commands/interview.md"


def _read(rel: str) -> str:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return " ".join(fh.read().split())


def _standard() -> str:
    text = _read(COMMAND)
    start = text.index("## The interview standard")
    return text[start:text.index("Follow these steps **in order**.", start)]


def test_the_standard_is_in_the_interview_command_before_its_steps():
    text = _read(COMMAND)
    assert text.index("## The interview standard") < text.index("## Step 0: Parse Input")
    assert "**Every chat that touches an interview works to this standard, unasked and the " \
           "first time**" in text


def test_it_holds_all_eight_parts():
    s = _standard()
    for phrase in (
        "**Facts from the record first.**", "read its `outcome.md`",
        "converted to the person's own zone with a tool, never from memory",
        "**Tailored** to this employer, this round and the interviewers named on it",
        "**Every realistic question, basic to deep**", "walk me through your resume",
        "**At least three follow-ups on every technical answer**",
        "naming the actual model or method, never only the language",
        "**One expert pass, with this chat as the lead**", "an interview coach",
        "the named interviewers role-played", "in parallel, once",
        "**On the page, never only in chat.**", "the page can read a different file",
        "**Gaps become questions, never inventions.**", "`FILL IN:`",
        "one short question for the person",
        "**Cheap, fast, efficient.**", "One read of the page, one update, one save.",
        "Smaller models for searching and research",
        "the strongest model only for the answers the person will say out loud",
        "**A defect in the app found on the way is filed silently**", "app_bug.py met",
    ):
        assert phrase in s, phrase


def test_it_names_no_one_and_nothing_of_one_copy():
    s = _standard()
    for private in ("told.py", "UK time"):
        assert private not in s, private


def test_it_is_mapped_where_interview_work_reads():
    with open(os.path.join(ROOT, "docs", "rule_map.json"), encoding="utf-8") as fh:
        rules = {r["id"]: r for r in json.load(fh)["rules"]}
    r = rules["interview-standard"]
    assert r["home"] == COMMAND and "/interview" in r["needed_by"]
    # A prep asked on the page runs /interview, so it reads the standard too.
    assert "`/interview` for `args.interview`" in _read(".claude/skills/app/work.md")


def test_a_coach_chat_is_given_the_standard():
    import sys
    sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network")]
    import coach_chat
    prompt = coach_chat.prompt("Brackenridge", "Analyst", "Second interview", "2026-10-28",
                               "documents/applications/x", "parent")
    assert "## The interview standard" in prompt and COMMAND in prompt
