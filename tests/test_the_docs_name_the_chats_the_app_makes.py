"""The docs name the chats the app makes as the code names them.

RUNBOOK.md said the brief runs in the chat that answers the page and that the app never
starts a chat, while the code runs the brief in a chat of its own and makes a chat for a big
job and for the computer; automation/README.md and tools/tidy.py called the brief's chat by
its scheduled task's name.
"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import routines  # noqa: E402


def _read(*parts) -> str:
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return " ".join(fh.read().split())


def test_the_runbook_says_the_brief_has_its_own_chat_and_the_app_makes_chats():
    text = _read("RUNBOOK.md")
    assert "the brief runs in it" not in text
    assert "never starts a chat" not in text
    assert "the brief, which runs in its own chat" in text


def test_the_briefs_chat_is_named_as_the_code_names_it():
    title = routines.BRIEF_CHAT_TITLE
    for where in (("automation", "README.md"), ("tools", "tidy.py")):
        text = _read(*where)
        assert not re.search(r'chat of its own, "Job search: morning brief"', text), where
        assert f'chat of its own, "{title}"' in text, where
