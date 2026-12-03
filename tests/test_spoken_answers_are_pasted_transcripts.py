"""Issue 367, "recording spoken answers": settled as the person's own voice notes, pasted.

The page asks for the capabilities it needs (user, db, downloads, comments, sample, assets)
and never the microphone: a recording would be a new permission on a private page, and the
app's rule is that it never records or transcribes anything (/interview, rule 6). Timed spoken
practice takes a transcript the person pastes from their phone's voice notes, checked for
filler, hedging and overruns. These pin that settlement, so a later change makes it on purpose.
"""
from __future__ import annotations

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(rel: str) -> str:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def test_the_page_never_asks_for_the_microphone():
    js = _read("templates/app/app.js")
    caps = re.search(r'for \(const n of (\[[^\]]*\])\) \{\s*CAP\[n\]', js)
    assert caps, "the page's capability list moved"
    assert "microphone" not in caps.group(1)
    for word in ("getUserMedia", "MediaRecorder", 'use("microphone")'):
        assert word not in js, word


def test_spoken_practice_takes_a_pasted_transcript():
    command = " ".join(_read(".claude/commands/interview.md").split())
    timed = command[command.index("### Timed spoken practice"):]
    assert "The app never records or transcribes anything." in timed
    assert "If they paste a transcript of what they said" in timed
    assert "voice notes" in timed
