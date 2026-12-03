"""Issue 371, item 6: a person asked a question, and the chat started work on it: a draft
rewritten, a record changed, a prep begun, none of which they asked for. One copy carried the
rule "answer it and stop" by hand, and chats still started work.

It is the app's own rule now, for every person: written where the work reads it (RUNBOOK.md,
beside reading a request, and the page's chat rules), mapped in docs/rule_map.json, read the
same way by the request-interpreter, and failed by the result-checker.
"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(rel: str) -> str:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return " ".join(fh.read().split())


def _rules() -> dict:
    with open(os.path.join(ROOT, "docs", "rule_map.json"), encoding="utf-8") as fh:
        return {r["id"]: r for r in json.load(fh)["rules"]}


def test_the_runbook_says_a_question_is_answered_and_nothing_more_is_done():
    text = _read("RUNBOOK.md")
    rule = text[text.index("**A question is answered, and nothing more is done.**"):][:1200]
    for phrase in ("answers it", "and stops", "no file changed", "no record touched",
                   "offered in one line at most", "done only once they say so",
                   "A request in the form of a question", "is a request",
                   "where it could be either, it is a question"):
        assert phrase in rule, phrase
    # Beside the rule on reading a request, which every chat is sent to.
    assert text.index("## Reading a request, and checking the answer") < text.index(
        "**A question is answered, and nothing more is done.**") < text.index(
        "## Commands and skills: what routes where")


def test_the_page_answers_a_question_without_doing_more():
    assert "**A question typed on the page is answered, and nothing more is done**" in _read(
        ".claude/skills/app/chat.md")


def test_the_rule_has_a_home_every_chat_that_answers_reads():
    rules = _rules()
    assert rules["answer-first"]["home"] == "RUNBOOK.md"
    assert {"routing", "page", "/interview"} <= set(rules["answer-first"]["needed_by"])
    assert rules["answer-first-page"]["home"] == ".claude/skills/app/chat.md"


def test_the_interpreter_reads_a_question_as_a_question_and_the_checker_fails_acting_on_one():
    interp = _read(".claude/agents/request-interpreter.md")
    assert "**A question asks for an answer, not for work.**" in interp
    assert "offer only, not done" in interp
    checker = _read(".claude/agents/result-checker.md")
    assert "**It acted on a question**" in checker
    assert "After a question, the one-line offer is right, not a fail." in checker
