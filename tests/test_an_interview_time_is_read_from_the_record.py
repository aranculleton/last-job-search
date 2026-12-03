"""An interview's day and time are read from the record and converted by the code, never by a chat.

A chat told a person their interview time from memory, converted to their zone by hand, and it
was 30 minutes out (issue 371). Now one command prints a round's day and time from outcome.md in
the person's own zone, with the invite's own clock beside it where the two differ
(`upcoming.py when`); the interview command and the app skill say to use it before stating any
time; and the page shows a round's time in both zones. The person and employers are the example
person's and the sample's, invented.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import app_model  # noqa: E402
import app_state  # noqa: E402

OUTCOME = os.path.join("documents", "applications", "thornbury_bank_risk_analyst_thornbury",
                       "outcome.md")
NOW = "2026-10-25T18:00:00Z"


@pytest.fixture()
def state(tmp_path):
    root = app_state.small(str(tmp_path / "s"))
    path = os.path.join(root, OUTCOME)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    # Booked on the employer's clock, in the week London is back on GMT and Toronto not yet on
    # EST: the gap is four hours on the 28th and five on 3 November, the kind of thing a hand
    # conversion gets wrong.
    text = re.sub(r"\(scheduled 2026-10-28, with", "(scheduled 2026-11-03, 09:00 America/Toronto, "
                  "with", text)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return root


def _env(root):
    env = dict(os.environ, LJS_PROFILE=app_state.EXAMPLE, LJS_STATE=root, LJS_COPY="private")
    env.pop("CLAUDE_CODE_REMOTE", None)
    return env


def test_the_command_prints_the_round_in_the_persons_zone_and_the_invites(state):
    got = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "upcoming.py"), "when",
                          "Thornbury", "--today", "2026-10-25"], env=_env(state),
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert got.returncode == 0, got.stdout + got.stderr
    line = got.stdout.strip()
    assert "Panel interview" in line
    assert "Tue 3 Nov 2026, 14:00 London time" in line
    assert "09:00 Toronto time, as the invite gives it" in line
    assert OUTCOME.replace(os.sep, "/") in line.replace(os.sep, "/")


def test_a_round_with_no_time_says_to_ask_and_none_on_record_says_so(tmp_path):
    root = app_state.small(str(tmp_path / "s"))
    cmd = [sys.executable, os.path.join(ROOT, "tools", "upcoming.py"), "when"]
    got = subprocess.run(cmd + ["Thornbury", "--today", "2026-10-25"], env=_env(root),
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert "no time on record yet. Ask, never guess it" in got.stdout
    none = subprocess.run(cmd + ["Nobody Such", "--today", "2026-10-25"], env=_env(root),
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert none.returncode == 1 and "never from memory" in none.stdout


def test_round_clock_names_the_invites_clock_only_where_it_differs():
    assert app_model.round_clock("2026-11-03", "09:00", "America/Toronto", "Europe/London") \
        == "09:00 Toronto time"
    # Its own zone, or one on the same clock that day, says nothing more.
    assert app_model.round_clock("2026-11-03", "09:00", "America/Toronto", "America/Toronto") == ""
    assert app_model.round_clock("2026-11-03", "09:00", "ET", "America/Toronto") == ""
    assert app_model.round_clock("2026-11-03", "09:00", "", "Europe/London") == ""
    assert app_model.round_clock("2026-11-03", "", "America/Toronto", "Europe/London") == ""


def test_the_page_model_carries_the_invites_clock_for_the_interview(state, tmp_path):
    out = str(tmp_path / "model.json")
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "app.py"), "model", "--now", NOW,
                    "--out", out], env=_env(state), check=True, capture_output=True)
    with open(out, encoding="utf-8") as fh:
        model = json.load(fh)
    iv = next(i for i in model["interviews"] if i["company"] == "Thornbury Bank")
    assert iv["when"] == "2026-11-03T14:00:00Z"
    assert iv["their_clock"] == "09:00 Toronto time"


NODE = shutil.which("node")


@pytest.mark.skipif(not NODE, reason="node is not installed")
def test_the_page_shows_the_round_in_both_zones():
    with open(os.path.join(ROOT, "templates", "app", "app.js"), encoding="utf-8") as fh:
        src = fh.read()
    m = re.search(r"\n  function ivWhen\(iv\) \{\n.*?\n  \}\n", src, re.S)
    assert m, "the page has no ivWhen: an interview's time in both zones"
    # Every interview's time on the page goes through it, never the bare fmtWhen.
    assert "fmtWhen(iv.when)" not in src.replace(m.group(0), "")
    script = """
const obj = (x) => (x && typeof x === "object" ? x : {});
const txt = (x) => (x == null ? "" : String(x));
const isDateOnly = (s) => /^\\d{4}-\\d{2}-\\d{2}$/.test(txt(s));
const tms = (s) => Date.parse(s);
const zone = () => "Europe/London";
const city = (z) => txt(z).split("/").pop().replace(/_/g, " ");
const fmtDay = () => "Tue 3 Nov";
const fmtWhen = (s) => "Tue 3 Nov, 14:00";
let HERE = "";
const clockParts = () => (HERE ? {main: "14:00 London time", here: HERE} : {main: "14:00", here: ""});
%s
const out = [ivWhen({when: "2026-11-03T14:00:00Z", their_clock: "09:00 Toronto time"})];
HERE = "06:00";
out.push(ivWhen({when: "2026-11-03T14:00:00Z", their_clock: "09:00 Toronto time"}));
out.push(ivWhen({when: "2026-11-03T14:00:00Z"}));
console.log(JSON.stringify(out));
""" % m.group(0)
    got = subprocess.run([NODE, "-e", script], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    assert json.loads(got.stdout) == [
        "Tue 3 Nov, 14:00 London time (09:00 Toronto time)",
        "Tue 3 Nov, 14:00 London time (09:00 Toronto time, 06:00 here)",
        "Tue 3 Nov, 14:00"]


def test_chats_are_told_to_read_the_time_with_the_command():
    for rel in (os.path.join(".claude", "commands", "interview.md"),
                # Not SKILL.md: the listener's card has no room (the ring budget), and a time
                # is said to the person only where chat.md is read.
                os.path.join(".claude", "skills", "app", "chat.md")):
        with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
            assert "python3 tools/upcoming.py when" in fh.read(), rel
