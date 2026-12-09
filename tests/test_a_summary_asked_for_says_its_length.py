"""Every place that asks a chat for a finished item's summary says how long it may be.

The steps printed `--summary "<one sentence>"`, and `app.py done` refused summaries of 19 and
25 words (page_db.SUMMARY_WORDS): one refusal, and one more call, for every job chat that ran
(the maintainer's copy, 2026-11). The cap is said where the summary is asked for.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]

import page_db  # noqa: E402
import repo_files  # noqa: E402

CAP = f"{page_db.SUMMARY_WORDS} words at most"
ASKED = re.compile(r'--summary\s+"(<one[^>"]*>)"')


def test_every_one_sentence_placeholder_carries_the_cap():
    files = [str(p) for p in repo_files.files(".claude/**/*.md")] + [
        os.path.join(ROOT, "tools", "app.py"), os.path.join(ROOT, "RUNBOOK.md")]
    seen, short = 0, []
    for f in files:
        with open(f, encoding="utf-8") as fh:
            text = fh.read()
        # Read whole: a placeholder can sit on the line after its flag.
        for m in ASKED.finditer(text):
            seen += 1
            if CAP not in m.group(1):
                line = text.count("\n", 0, m.start()) + 1
                short.append(f"{os.path.relpath(f, ROOT)}:{line}: {m.group(1)}")
    assert seen >= 3, "the placeholders moved: find where the summary is asked for now"
    assert short == []


def test_the_command_says_it_too():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "app.py"), "done", "-h"],
                         capture_output=True, encoding="utf-8", errors="replace").stdout
    assert CAP in " ".join(out.split())
