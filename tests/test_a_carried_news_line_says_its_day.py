"""A news line carried from an earlier brief says its day, never a time word from that day.

The maintainer's copy, 2026-12-09: the brief of 9 December carried, under "Also from earlier
briefs.", a line the brief of 8 December had found, still saying "tomorrow, Wed 9 Dec" on the
day it meant. Time words were read against the piece's own date only, so a line whose piece was
dated that day or later, dated in other words ("8 Dec"), or not dated at all kept its
"tomorrow"; and one dated the day before said "9 Dec, Wed 9 Dec". A time word with its day
beside it is now the day alone, and a line with no date of its own reads its time words
against the day its brief found it.

Every employer and person here is invented.
"""
from __future__ import annotations

import datetime as dt
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network")]
EXAMPLE = os.path.join(ROOT, "profile.example")

import brief  # noqa: E402

DAY = dt.date(2026, 12, 9)


def _carried(tmp_path, line, found="2026-12-08"):
    d = tmp_path / "briefs"
    d.mkdir(exist_ok=True)
    (d / ("%s.md" % found)).write_text("# Brief, %s\n\n## News\n\nFrom search results.\n\n- %s\n"
                                       % (found, line), encoding="utf-8")
    got, _day = brief.carry_news(DAY, brief.NEWS_MAX, paths=[str(d / ("%s.md" % found))])
    assert len(got) == 1, got
    return got[0]


@pytest.mark.parametrize("line,source", [
    # Dated the day before: "tomorrow" was read as "9 Dec", beside the day already said.
    ("Kestrel Mutual opens its Leeds hub tomorrow, Wed 9 Dec (Example Times, 2026-12-08, "
     "https://example.com/a). Worth a line to Ana Rook.", "(Example Times, 2026-12-08, "),
    # Dated the day it meant: nothing was read.
    ("Kestrel Mutual opens its Leeds hub tomorrow, Wed 9 Dec (Example Times, 2026-12-09, "
     "https://example.com/b). Worth a line to Ana Rook.", "(Example Times, 2026-12-09, "),
    # Dated in words: nothing was read.
    ("Kestrel Mutual opens its Leeds hub tomorrow (Wed 9 Dec) (Example Times, 8 Dec, "
     "https://example.com/c). Worth a line to Ana Rook.", "(Example Times, 8 Dec, "),
    # Its link alone, no brackets: nothing was read.
    ("Kestrel Mutual opens its Leeds hub tomorrow, Wed 9 Dec. Worth a line to Ana Rook. "
     "https://example.com/d", "https://example.com/d"),
], ids=["dated-the-day-before", "dated-the-day", "dated-in-words", "link-only"])
def test_a_time_word_beside_its_day_is_carried_as_the_day_alone(tmp_path, line, source):
    got = _carried(tmp_path, line)
    assert "tomorrow" not in got.lower(), got
    assert got.startswith("Kestrel Mutual opens its Leeds hub Wed 9 Dec"), got
    assert got.count("9 Dec") == 1, got
    # Where it came from and how to use it are kept as they were.
    assert source in got and "Worth a line to Ana Rook." in got


def test_a_line_with_no_date_of_its_own_reads_its_time_words_against_the_day_it_was_found(
        tmp_path):
    got = _carried(tmp_path, "Larkspur Retail holds a hiring day tomorrow. Worth going. "
                             "https://example.com/e")
    assert got == "Larkspur Retail holds a hiring day 9 Dec. Worth going. https://example.com/e"
    # Carried from further back, the same word is that brief's tomorrow.
    got = _carried(tmp_path, "Larkspur Retail holds a hiring day tomorrow. Worth going. "
                             "https://example.com/f", found="2026-12-03")
    assert got.startswith("Larkspur Retail holds a hiring day 4 Dec.")


def test_the_day_alone_is_kept_and_a_word_with_no_day_reads_as_before():
    # On its own day the line is as it was written: "tomorrow" is true that day.
    line = ("Kestrel Mutual opens its Leeds hub tomorrow, Wed 9 Dec (Example Times, 2026-12-08, "
            "https://example.com/a). Use it.")
    assert brief.news_as_of(line, dt.date(2026, 12, 8)) == line
    assert brief.news_as_of(line, DAY).startswith("Kestrel Mutual opens its Leeds hub Wed 9 Dec (")
    for said, meant in (("tomorrow (9 December)", "9 December"),
                        ("Wed 9 Dec (tomorrow)", "Wed 9 Dec"),
                        ("next week, 14 Dec", "14 Dec"),
                        ("on Wednesday, 9 Dec, tomorrow", "on Wednesday, 9 Dec")):
        assert brief.said_days("Kestrel Mutual opens a hub %s" % said) == \
            "Kestrel Mutual opens a hub %s" % meant
    # A time word with no day beside it, or a date that is not one, stays for news_as_of.
    for words in ("results tomorrow, may 2026 be better", "the 9 Dec numbers today's way",
                  "a hub on 9 Dec, today's news"):
        assert brief.said_days(words) == words


def _state(tmp_path) -> str:
    d = str(tmp_path / "state")
    shutil.copytree(os.path.join(EXAMPLE, "state"), d)
    prof = str(tmp_path / "profile")
    shutil.copytree(EXAMPLE, prof, ignore=shutil.ignore_patterns("state", "tips.json"))
    return d


def _run(state, *args, stdin=None):
    env = dict(os.environ, LJS_PROFILE=os.path.join(os.path.dirname(state), "profile"),
               LJS_STATE=state, PYTHONIOENCODING="utf-8",
               LJS_BRIEF_SYNC=os.path.join(state, "sync.txt"))
    env.pop("CLAUDE_CODE_REMOTE", None)
    return subprocess.run([sys.executable, os.path.join(ROOT, "tools", "brief.py"), *args],
                          cwd=ROOT, env=env, capture_output=True, text=True, input=stdin,
                          encoding="utf-8", timeout=120)


def test_the_briefs_also_from_earlier_briefs_says_the_day(tmp_path):
    state = _state(tmp_path)
    _run(state, "--today", "2026-12-08", "--write")
    _run(state, "news", "--today", "2026-12-08", stdin=(
        "- Kestrel Mutual opens its Leeds hub tomorrow, Wed 9 Dec (Example Times, 2026-12-09, "
        "https://example.com/k). Worth a line to Ana Rook.\n"
        "- Larkspur Retail holds a hiring day tomorrow (Example Post, 2026-12-08, "
        "https://example.com/l). Worth going.\n"))
    _run(state, "--today", "2026-12-09", "--write")
    _run(state, "news", "--today", "2026-12-09", stdin=(
        "- Brackmoor Retail names a new chief data officer (Example Times, 2026-12-09, "
        "https://example.com/m). A question for any interview there.\n"))
    news = open(os.path.join(state, "documents", "briefs", "2026-12-09.md"),
                encoding="utf-8").read().split("## News", 1)[1]
    also = news.split(brief.NEWS_ALSO, 1)[1]
    assert "Kestrel Mutual opens its Leeds hub Wed 9 Dec (" in also, news
    assert "Larkspur Retail holds a hiring day 9 Dec (" in also, news
    assert "tomorrow" not in also.lower(), news
