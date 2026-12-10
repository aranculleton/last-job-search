"""The brief is gathered by code in one command, so a scheduled run reads it once.

A run used to read the state files, the last brief, the last pack, every owed contact's
thread and the publisher pages itself, in a chat that re-read all of it on every one of some
thirty calls (1.5M to 2.5M tokens a run, the cost audit of 2026-10-25). tools/brief.py reads
them and prints the message with the news still to fill, under 2,500 characters, and under
two seconds on a large state. Invented people only, no network.
"""
from __future__ import annotations

import datetime as dt
import os
import random
import re
import shutil
import subprocess
import sys
import time

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "network")]
EXAMPLE = os.path.join(ROOT, "profile.example")
TODAY = "2026-10-25"

import brief  # noqa: E402


def _state(tmp_path) -> str:
    d = str(tmp_path / "state")
    shutil.copytree(os.path.join(EXAMPLE, "state"), d)
    return d


def _profile(state) -> str:
    """A copy of the example profile beside the state: --write keeps the tip line's record
    in the profile (tools/tips.py), and the example person's own folder is never written."""
    d = os.path.join(os.path.dirname(state), "profile")
    if not os.path.isdir(d):
        shutil.copytree(EXAMPLE, d, ignore=shutil.ignore_patterns("state", "tips.json"))
    return d


def _run(state, *args, stdin=None, env_extra=None):
    env = dict(os.environ, LJS_PROFILE=_profile(state), LJS_STATE=state, PYTHONIOENCODING="utf-8",
               LJS_BRIEF_SYNC=os.path.join(state, "sync.txt"))
    env.pop("CLAUDE_CODE_REMOTE", None)
    env.update(env_extra or {})
    return subprocess.run([sys.executable, os.path.join(ROOT, "tools", "brief.py"), *args],
                          cwd=ROOT, env=env, capture_output=True, text=True, input=stdin,
                          encoding="utf-8", timeout=120)


# ------------------------------------------------------------------ the example person

def test_the_text_is_the_message_then_the_lines_for_claude(tmp_path):
    r = _run(_state(tmp_path), "--today", TODAY)
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert len(out) <= brief.TEXT_MAX
    head = out.splitlines()[0]
    assert head == "Sunday brief: 2 owed · 1 application live · 0 interviews"
    # The lead says where the search is: someone is waiting on a reply.
    assert "waiting on you: Juno (Larkspur Retail)" in out
    assert "\nOwed\n- Juno Castellan (Larkspur Retail): CV owed" in out
    three = out.split("Next three\n", 1)[1].split("\n\n", 1)[0].splitlines()
    assert [ln[:3] for ln in three] == ["1. ", "2. ", "3. "]
    assert "<NEWS>" in out
    claude = out.split("FOR CLAUDE, never in the message:\n", 1)[1]
    searches = claude.split("given these searches: ", 1)[1].split("\n", 1)[0].split(" | ")
    assert 1 <= len(searches) <= 6
    assert "Larkspur Retail UK news" in searches[0]   # an employer in play comes first, placed
    assert "—" not in out


def test_with_a_page_the_chat_gets_the_headline_the_lead_and_the_link(tmp_path):
    """A brief run in a chat posted the whole phone message there (Owed, Since, Next three,
    News) while the page held all of it (the maintainer, 2026-11-04). With a page, the chat's
    message is the headline, the lead and the page's link; the push is unchanged."""
    import json
    state = _state(tmp_path)
    page = "https://claude.ai/code/artifact/example-brief-page"
    with open(os.path.join(_profile(state), "app.json"), "w", encoding="utf-8") as fh:
        json.dump({"url": page}, fh)
    r = _run(state, "--today", TODAY)
    assert r.returncode == 0, r.stderr
    message = r.stdout.split("\nFOR CLAUDE", 1)[0].strip().splitlines()
    assert message[0] == "Sunday brief: 2 owed · 1 application live · 0 interviews"
    assert "waiting on you: Juno (Larkspur Retail)" in message[1]
    assert message[-1] == "Your page: " + page + "#todo"
    assert len([ln for ln in message if ln]) == 3, message
    for gone in ("Owed", "Next three", "News", "<NEWS>"):
        assert gone not in message
    claude = r.stdout.split("FOR CLAUDE, never in the message:\n", 1)[1]
    assert "news reader" in claude or "news-reader" in claude   # the page still gets the news
    # No page: the whole message, as before.
    b = {"weekday": "Sunday", "counts": {"owed": 1, "applications": 0, "interviews": 0},
         "lead": "x", "owed": [{"text": "one"}], "set_aside": [], "lines": [],
         "since_counts": {"sent": 0, "replies": 0, "interviews": 0, "offers": 0, "rejections": 0},
         "since": "2026-10-20", "next_three": ["a"], "url": "", "tip": ""}
    assert "Owed" in brief.message_lines(b)
    paged = brief.message_lines(dict(b, page=page, url=page + "#todo",
                                     sync={"questions": ["q1", "q2"]}))
    assert paged == [brief.headline(b), "x", "", "2 questions wait for you on your page.", "",
                     "Your page: " + page + "#todo"]
    # Applications this run closed as no reply are said in the short message too: with only
    # the headline, the counts fell from 66 to 19 over three days and nothing said why (the
    # maintainer's copy, 2026-12-07 to 12-09). Only once written, never on a dry run.
    closed = [{"company": "Larkspur Retail", "role": "Analyst"}] * 14
    said = brief.message_lines(dict(b, page=page, url=page, closed=closed, written=True))
    assert ("14 applications with no reply in 45 days were closed, so the counts above are "
            "lower. Say if any is still open.") in said
    assert said[-1] == "Your page: " + page
    assert not brief.closed_said(dict(b, closed=closed, written=False))
    assert brief.closed_said(dict(b, closed=closed[:1], written=True))[0].startswith(
        "One application with no reply in 45 days was closed")


def test_the_same_state_prints_the_same_text(tmp_path):
    state = _state(tmp_path)
    assert _run(state, "--today", TODAY).stdout == _run(state, "--today", TODAY).stdout


def test_without_write_nothing_is_written(tmp_path):
    state = _state(tmp_path)
    before = open(os.path.join(state, "job_search_tracker.csv"), encoding="utf-8").read()
    _run(state, "--today", TODAY)
    assert not os.path.exists(os.path.join(state, "documents"))
    assert open(os.path.join(state, "job_search_tracker.csv"), encoding="utf-8").read() == before


def test_write_does_the_upkeep_and_keeps_the_record_and_the_pack(tmp_path):
    state = _state(tmp_path)
    r = _run(state, "--today", TODAY, "--write")
    assert r.returncode == 0, r.stderr
    record = open(os.path.join(state, "documents", "briefs", TODAY + ".md"), encoding="utf-8").read()
    for heading in ("## Where the search is", "## Owed", "## Since the last brief", "## Next three",
                    "## News"):
        assert heading in record
    assert brief.NEWS_HOLDER in record
    # The application gone quiet is closed as no reply, as the brief always did.
    assert "Closing as no reply: Larkspur Retail" in record
    tracker = open(os.path.join(state, "job_search_tracker.csv"), encoding="utf-8").read()
    assert "closed as no_response" in tracker
    pack = open(os.path.join(state, "documents", "network", "followup_pack_%s.md" % TODAY),
                encoding="utf-8").read()
    assert "## Needs writing" in pack and "Juno Castellan" in pack


def test_the_page_builds_its_own_brief_and_the_old_json_is_gone(tmp_path):
    """brief.py --json built the page's brief, due and messages a second way, with ids of
    its own, and nothing ran it: the page's come from tools/app_model.py (2026-10-25)."""
    assert not hasattr(brief, "page_parts")
    r = _run(_state(tmp_path), "--today", TODAY, "--json")
    assert r.returncode == 2 and "--json" in r.stderr


# ------------------------------------------------------------------ the news

def test_news_goes_into_the_record_once_and_a_freeze_is_noted_on_a_live_application(tmp_path):
    state = _state(tmp_path)
    _run(state, "--today", "2026-09-20", "--write")
    items = ("- Larkspur Retail pauses hiring at its Leeds head office, with a hiring freeze "
             "until spring (Example Times, 2026-09-18, https://example.com/news/1). An employer "
             "you applied to.\n"
             "- Bank of England holds rates (Example Times, 2026-09-18, https://example.com/news/2). "
             "Your market.\n")
    r = _run(state, "news", "--today", "2026-09-20", stdin=items)
    assert "news: 2 kept" in r.stdout and "noted on the tracker for Larkspur Retail" in r.stdout
    tracker = open(os.path.join(state, "job_search_tracker.csv"), encoding="utf-8").read()
    assert "2026-09-20: news: Larkspur Retail pauses hiring" in tracker
    # The next brief leaves out a link an earlier one sent.
    _run(state, "--today", "2026-09-24", "--write")
    r = _run(state, "news", "--today", "2026-09-24", stdin=items)
    assert "news: 0 kept; 2 left out, already sent" in r.stdout
    record = open(os.path.join(state, "documents", "briefs", "2026-09-24.md"), encoding="utf-8").read()
    # Never "Nothing new" (the maintainer, 2026-11-02): with nothing new, the last brief's
    # items are carried, with the day they are from, and the message gets them too.
    assert "Nothing new" not in record and "Carried from the brief of 2026-09-20." in record
    assert record.rstrip().endswith("Your market.")
    assert "carried 2 from the brief of 2026-09-20" in r.stdout
    assert "for the message" in r.stdout and "- Bank of England holds rates" in r.stdout
    # The reader's own "Nothing new." is no news item (it was kept as a sourced one, 2026-11-02).
    r = _run(state, "news", "--today", "2026-09-24", stdin="Nothing new.\n")
    assert "news: 0 kept" in r.stdout, r.stdout
    # The since date is the last brief's.
    assert "Since 2026-09-20." in record


# What the news watches is each person's own (the maintainer, 2026-11-02: "dont different
# things affect everyones situation? why would you hardcode this"). 4.6 searched five fixed
# kinds for everyone, from tables of central banks and countries; now the brief searches the
# employers in play, then the person's own list, in their words and their order.
def _with(monkeypatch, location="Somewhere, Elsewhere", watch=(), leave_out=None):
    got = {"identity.location": location, "brief.watch": list(watch),
           "brief.leave_out": leave_out}
    monkeypatch.setattr(brief.person, "get", lambda k, d=None: got.get(k, d) if got.get(k) is not None else d)


_DAY = dt.date(2026, 10, 25)


@pytest.mark.parametrize("watch", [
    [{"what": "NHS band 5 pay talks", "every": "month"},
     {"what": "Leeds hospital nursing jobs", "every": "day"}],
    [{"what": "Graduate visa rule changes", "every": "week"},
     {"what": "trainee solicitor intake Bristol", "every": "week"}],
    [{"what": "Lisboa tecnologia contratações", "every": "day"}],
])
def test_each_person_is_searched_for_what_their_own_list_says(monkeypatch, watch):
    _with(monkeypatch, watch=watch)
    q = brief.queries(_DAY, ["Vale Verde Hospital"], searched={})
    assert q[0] == "Vale Verde Hospital Elsewhere news October 2026"   # placed by their words
    assert q[1:] == ["%s October 2026" % w["what"] for w in watch]
    assert not any(re.search(r"\b(?:bank|interest rate|central)\b", x, re.I) for x in q)


def test_no_kind_of_news_is_decided_for_anyone(monkeypatch):
    for gone in ("CENTRAL_BANK", "BANK_DECISION", "EURO", "COUNTRY", "LANGUAGE", "NEVER_OFF",
                 "rights_term", "country_name", "target_names"):
        assert not hasattr(brief, gone), gone
    _with(monkeypatch, location="")
    assert brief.queries(_DAY, [], searched={}) == []                   # nothing said: nothing searched
    assert brief.queries(_DAY, ["Quayside"], searched={}) == ["Quayside news October 2026"]


def test_the_searches_stay_at_six_with_the_employers_in_play_first(monkeypatch):
    watch = [{"what": "thing %d" % n, "every": "day"} for n in range(8)]
    _with(monkeypatch, watch=watch)
    q = brief.queries(_DAY, ["Larkspur Retail", "Fernhill Freight", "Quayside"], searched={})
    assert len(q) == 6 and q[0].startswith("Larkspur Retail") and q[1].startswith("Fernhill")
    assert q[2:] == ["thing %d October 2026" % n for n in range(4)]
    _with(monkeypatch, watch=watch, leave_out=["employers"])
    assert brief.queries(_DAY, ["Larkspur Retail"], searched={})[0] == "thing 0 October 2026"


def test_each_watched_thing_is_searched_as_often_as_it_changes(monkeypatch):
    watch = [{"what": "daily thing", "every": "day"}, {"what": "weekly thing", "every": "week"},
             {"what": "monthly thing", "every": "month"}, {"what": "new thing", "every": "month"}]
    seen = {"daily thing": _DAY - dt.timedelta(days=1), "weekly thing": _DAY - dt.timedelta(days=3),
            "monthly thing": _DAY - dt.timedelta(days=20)}
    due = [w["what"] for w in brief.due_watch(_DAY, watch, seen)]
    # Their first, the most important, leads when due (engine audit 23, 2026-11-03); the rest
    # the longest waiting first.
    assert due == ["daily thing", "new thing"]
    later = _DAY + dt.timedelta(days=8)
    assert [w["what"] for w in brief.due_watch(later, watch, seen)] == [
        "daily thing", "new thing", "monthly thing", "weekly thing"]


def test_what_outranks_everything_is_searched_every_morning(monkeypatch):
    """Engine audit 23: a work permit the profile says "outranks everything else" went to the
    wider searches, behind items that had waited longer, while two employers led the brief."""
    watch = [{"what": "work permit changes", "every": "day"}] + [
        {"what": "thing %d" % n, "every": "week"} for n in range(6)]
    _with(monkeypatch, watch=watch)
    seen = {"work permit changes": _DAY - dt.timedelta(days=1)}
    q = brief.queries(_DAY, ["Larkspur Retail", "Fernhill Freight"], searched=seen)
    assert q[2] == "work permit changes October 2026", q


def test_a_list_from_anywhere_is_checked_never_trusted(monkeypatch):
    got = brief.watch_list([{"what": "  pay   talks ", "every": "fortnight"}, "a plain string",
                            {"what": ""}, {"what": "PAY TALKS"}, 7, {"what": "mine", "by": "you"}])
    assert got == [{"what": "pay talks", "every": "week"}, {"what": "a plain string", "every": "week"},
                   {"what": "mine", "every": "week", "by": "you"}]


def _person_json(state) -> str:
    return os.path.join(_profile(state), "person.json")


def _watch_of(state) -> list:
    import json
    return json.load(open(_person_json(state), encoding="utf-8"))["brief"].get("watch")


def test_claude_writes_the_list_and_the_persons_own_choices_stand(tmp_path):
    import json
    state = _state(tmp_path)
    r = _run(state, "watch", "add", "Manchester tram strike", "--every", "day")
    assert r.returncode == 0, r.stderr
    r = _run(state, "watch", "drop", "UK settled status rule changes")
    assert r.returncode == 0, r.stderr
    rewrite = [{"what": "UK settled status rule changes", "every": "week"},
               {"what": "Salford logistics hiring", "every": "day"}]
    r = _run(state, "watch", "write", stdin=json.dumps(rewrite))
    assert r.returncode == 0, r.stderr
    whats = [w["what"] for w in _watch_of(state)]
    # The person's own stays, what they took off is not written back, Claude's earlier go.
    assert whats == ["Manchester tram strike", "Salford logistics hiring"]
    assert "theirs" in r.stdout
    assert _run(state, "watch", "write", stdin="[]").returncode == 2
    assert _run(state, "watch", "drop", "never on it").returncode == 2


def test_the_list_is_written_again_when_the_profile_it_came_from_changes(tmp_path):
    import json
    state = _state(tmp_path)
    r = _run(state)
    assert "what the news watches needs writing (the profile" not in r.stdout
    assert "needs writing (none written yet)" not in r.stdout       # the example has a list
    _run(state, "watch", "write", stdin=json.dumps([{"what": "UK freight outlook", "every": "month"}]))
    assert "needs writing" not in _run(state, "watch").stdout
    md = os.path.join(_profile(state), "CLAUDE.md")
    text = open(md, encoding="utf-8").read()
    with open(md, "w", encoding="utf-8") as fh:
        fh.write(text.replace("Manchester", "Glasgow", 1))
    assert "needs writing: the profile changed" in _run(state, "watch").stdout
    out = _run(state, "--today", TODAY).stdout
    assert "what the news watches needs writing (the profile changed since it was written)" in out
    # An older profile with no list at all is asked for one, never left with no news.
    p = _person_json(state)
    d = json.load(open(p, encoding="utf-8"))
    d.pop("brief")
    json.dump(d, open(p, "w", encoding="utf-8"))
    assert "needs writing (none written yet)" in _run(state, "--today", TODAY).stdout


def test_what_a_brief_searched_waits_its_turn_at_the_next(tmp_path):
    state = _state(tmp_path)
    first = _run(state, "--today", "2026-10-26", "--write").stdout
    assert "UK settled status rule changes October 2026" in first
    # Planned at the gather, and searched only once the news step took what the reader found.
    assert "settled status" in _run(state, "--today", "2026-10-27").stdout.split(
        "given these searches: ", 1)[1].split("\n", 1)[0]
    _run(state, "news", "--today", "2026-10-26", stdin="Nothing new.\n")
    nxt = _run(state, "--today", "2026-10-27").stdout
    assert "Manchester supply chain and logistics analyst hiring or layoffs October 2026" in nxt
    assert "settled status" not in nxt.split("given these searches: ", 1)[1].split("\n", 1)[0]
    week = _run(state, "--today", "2026-11-02").stdout
    # In a month's first week a search carries no month: "November 2026" on the 2nd found
    # almost nothing (2026-11-02).
    line = week.split("given these searches: ", 1)[1].split("\n", 1)[0]
    assert "UK settled status rule changes" in line and "November 2026" not in line, line


def test_what_counts_is_the_persons_own_line_where_they_wrote_one():
    md = ("## This search's automation\n\n- **Morning brief, what counts for this search**: "
          "employers in process; the permit, which outranks everything.\n")
    assert brief.what_counts(md).startswith("Morning brief, what counts")
    assert brief.what_counts("# nothing here\n") == brief.WHAT_COUNTS
    assert brief.what_counts("", [{"what": "NHS band 5 pay talks"}]).endswith(": NHS band 5 pay talks")


# ------------------------------------------------------------------ the sync's output

def _log(path, today, body, exit_=0, earlier=""):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("date: %s\nexit: %d\nearlier: %s\nsetup: \n---\n%s" % (today, exit_, earlier, body))


def test_what_the_sync_printed_is_decided_into_lines(tmp_path):
    p = str(tmp_path / "sync.txt")
    _log(p, TODAY, "sync_app: following the app's releases.\n"
                   "Update waiting. Claude: tell the person this once, at the end of your reply, "
                   "in these words; the app updates only when they say so:\n"
                   '  An update is waiting: the brief costs less. Say "update" when you want it.\n'
                   "Improvements waiting for your search (2):\n"
                   "  Claude applies these itself, in the background. Nothing for you to do:\n"
                   "    - Your job boards rebuilt.  [boards-v4]\n"
                   "  These need you: one short question each, on the page as a To do card:\n"
                   "    - Shall I set your brief up the new way?  [routines]\n"
                   "  Claude: start a background agent now.\n"
                   "Claude, not for the person: their own tests, 2 now fail after this update.\n"
                   "  2 use parts of the app this update removed: brief.old (2).\n"
                   "Claude: CLAUDE.md changed. A chat that was already open is still following "
                   "the copy it read when it started.\n",
         earlier="origin/claude/ops-2026-10-22-morning_brief")
    got = brief.read_sync(dt.date(2026, 10, 25), p)
    assert got["update"].startswith("An update is waiting: the brief costs less.")
    assert got["upgrades"] == ["Your job boards rebuilt.  [boards-v4]"]
    assert got["questions"] == ["Shall I set your brief up the new way?  [routines]"]
    assert got["earlier"] == ["origin/claude/ops-2026-10-22-morning_brief"]
    assert got["for_claude"][0].startswith("their own tests, 2 now fail after this update. 2 use")
    assert got["for_claude"][1].startswith("CLAUDE.md changed: read it again")
    # Yesterday's log is not today's.
    assert brief.read_sync(dt.date(2026, 10, 26), p) == {}


def test_an_update_waiting_is_said_once_and_blocked_sites_open_the_message(tmp_path):
    state = _state(tmp_path)
    log = os.path.join(state, "sync.txt")
    body = ("Job sites blocked. Claude: before anything else, tell the person this, in these "
            "words, and run no search until they say it is done:\n"
            "  This chat can't reach job sites yet (LinkedIn).\n"
            "Update waiting. Claude: tell the person this once:\n"
            '  An update is waiting: small fixes. Say "update" when you want it.\n')
    _log(log, "2026-10-22", body)
    first = _run(state, "--today", "2026-10-22", "--write").stdout
    assert "This chat can't reach job sites yet (LinkedIn)." in first
    assert 'An update is waiting: small fixes.' in first
    _log(log, "2026-10-25", body)
    again = _run(state, "--today", "2026-10-25", "--write").stdout
    assert "This chat can't reach job sites yet" in again     # every run until it is fixed
    assert "An update is waiting" not in again                  # the last brief said it


def test_a_stopped_sync_and_upgrades_reach_claude_not_the_person(tmp_path):
    state = _state(tmp_path)
    _log(os.path.join(state, "sync.txt"), TODAY,
         "sync_app: stopped: uncommitted work.\n", exit_=1)
    out = _run(state, "--today", TODAY, "--write").stdout
    msg, claude = out.split("FOR CLAUDE, never in the message:\n", 1)
    assert "Today's check for app updates did not finish" in msg
    assert "sync_app" not in msg
    assert "the update check stopped (exit 1)" in claude


# ------------------------------------------------------------------ a large state

def _big_state(root, contacts=400, rows=200, seed=7, today=dt.date(2026, 10, 25)):
    import csv
    rnd = random.Random(seed)
    first = ["Ash", "Bea", "Cal", "Dee", "Eli", "Fen", "Gus", "Hal", "Ivo", "Jem", "Kit", "Lux"]
    last = ["Brook", "Carrow", "Dunmore", "Ewell", "Farrant", "Gale", "Holm", "Ibsley"]
    firms = ["Fernhill Freight", "Larkspur Retail", "Quayside Foods", "Kestrel Mutual",
             "Oakmere Foods", "Saltmarsh Analytics", "Brackmoor Retail", "Ellerwick Trust"]
    cols = ["contact_id", "name", "title", "company", "company_key", "location", "linkedin_url",
            "email", "tier", "route", "route_detail", "referred_by", "signal", "signal_date",
            "first_contacted", "channel", "status", "next_action", "next_action_due", "outcome",
            "linked_application", "notes"]
    tcols = ["contact_id", "date", "direction", "channel", "scenario", "summary", "full_text"]
    rcols = ["date", "company", "sector", "role", "role_type", "channel", "status",
             "contact_person", "fit_rating", "notes", "cv_file", "cover_letter_file", "source",
             "deadline"]
    crow, trow, rrow = [], [], []
    for i in range(contacts):
        name = "%s %s%d" % (rnd.choice(first), rnd.choice(last), i)
        firm = rnd.choice(firms)
        st = rnd.choice(["not_contacted", "awaiting_reply", "replied_needs_response",
                         "in_conversation", "awaiting_reply"])
        sent = today - dt.timedelta(days=rnd.randint(3, 80))
        crow.append({"contact_id": "c%04d" % i, "name": name, "company": firm,
                     "title": rnd.choice(["Data Analyst", "Head of Planning", "Talent Partner"]),
                     "location": "Manchester, England, United Kingdom", "channel": "linkedin",
                     "status": st, "first_contacted": "" if st == "not_contacted" else sent.isoformat()})
        if st == "not_contacted":
            continue
        trow.append({"contact_id": "c%04d" % i, "date": sent.isoformat(), "direction": "outbound",
                     "channel": "linkedin", "scenario": "first_note", "summary": "first note",
                     "full_text": "Hi %s, how is the team at %s set up?" % (name.split()[0], firm)})
        if st in ("replied_needs_response", "in_conversation"):
            trow.append({"contact_id": "c%04d" % i, "date": (sent + dt.timedelta(days=2)).isoformat(),
                         "direction": "inbound", "channel": "linkedin", "scenario": "detailed_generous",
                         "summary": "replied", "full_text": "Happy to chat next week."})
    for i in range(rows):
        rrow.append({"date": (today - dt.timedelta(days=rnd.randint(1, 120))).isoformat(),
                     "company": rnd.choice(firms) + (" %d" % i if i % 3 else ""),
                     "role": rnd.choice(["Data Analyst", "Demand Planner"]), "channel": "company site",
                     "status": rnd.choice(["applied", "applied", "drafted", "rejected", "interview"]),
                     "fit_rating": "70", "notes": "invented row"})
    os.makedirs(root, exist_ok=True)
    for name, c, data in (("network_contacts.csv", cols, crow), ("network_threads.csv", tcols, trow),
                          ("job_search_tracker.csv", rcols, rrow)):
        with open(os.path.join(root, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=c)
            w.writeheader()
            for r in data:
                w.writerow({k: r.get(k, "") for k in c})


@pytest.mark.timing
@pytest.mark.parametrize("write", [False, True])
def test_a_large_state_is_gathered_in_under_two_seconds_and_stays_short(tmp_path, write):
    """What the state's size costs the brief, timed against a small state's run, which pays
    the same fixed costs: starting Python and git, about half a second on a Windows runner
    busy with the suite's other workers, where the same run read 2.31s (2026-10-29)."""
    small = str(tmp_path / "small")
    _big_state(small, contacts=10, rows=5)
    state = str(tmp_path / "big")
    _big_state(state)
    flags = ["--write"] if write else []
    start = time.monotonic()
    _run(small, "--today", TODAY, *flags)
    fixed = time.monotonic() - start
    start = time.monotonic()
    r = _run(state, "--today", TODAY, *flags)
    took = time.monotonic() - start
    assert r.returncode == 0, r.stderr
    assert took - fixed < 2.0, f"{took:.2f}s, of which {fixed:.2f}s any run takes"
    # The message stays short; the lines for Claude are never cut (a cut at TEXT_MAX fell on
    # the republish and the page's update, 2026-11-02), and stay cheap.
    message, claude = r.stdout.split("FOR CLAUDE, never in the message:", 1)
    assert len(message) <= brief.TEXT_MAX and "cut at" not in r.stdout
    assert len(claude) <= 2000, len(claude)
    assert r.stdout.count("\n- ") >= 4


def test_the_start_keeps_the_syncs_output_and_gathers_in_a_fresh_process(tmp_path, monkeypatch):
    calls = []

    class Done:
        def __init__(self, rc=0, out=""):
            self.returncode, self.stdout, self.stderr = rc, out, ""

    def fake(argv, **kw):
        calls.append(list(argv))
        if "sync_app.py" in " ".join(argv):
            return Done(0, '  An update is waiting: small fixes. Say "update" when you want it.\n')
        if argv[:1] == ["git"] and "for-each-ref" in argv:      # land.waiting
            return Done(0, "origin/claude/ops-2026-10-22-morning_brief\n")
        if argv[:1] == ["git"] and "log" in argv and "--name-only" in argv:   # its own files
            return Done(0, "\x01Morning brief 2026-10-22\0documents/briefs/2026-10-22.md\0")
        if argv[:1] == ["git"] and "diff" in argv:
            return Done(0, "documents/briefs/2026-10-22.md\0")
        return Done(0)

    log = str(tmp_path / "sync.txt")
    monkeypatch.setenv("LJS_BRIEF_SYNC", log)
    monkeypatch.setattr(brief.subprocess, "run", fake)
    # Work off master a day or more is what the brief names (land.stranded, X-30).
    import land
    monkeypatch.setattr(land, "stranded", lambda root=None, fetch=False: {
        "origin/claude/ops-2026-10-22-morning_brief": 2}, raising=False)
    assert brief.start(["--on", "a model", "--write"], "a model") == 0
    sync = next(c for c in calls if "sync_app.py" in " ".join(c))
    assert sync[-3:] == ["--if-stale", "--on", "a model"]
    # The gather is a new process, so an update the sync just took is the code that runs. The
    # run's one day goes with it (BT-6: the person's day, chosen once at the start).
    day = brief._today().isoformat()
    assert calls[-1][1].endswith("brief.py") and calls[-1][2:] == ["--on", "a model", "--write",
                                                                    "--today", day]
    got = brief.read_sync(brief._today(), log)
    assert got["update"].startswith("An update is waiting") and got["earlier"]


def test_a_search_with_nothing_in_it_still_gets_a_brief_with_three_things(tmp_path):
    state = str(tmp_path / "empty")
    os.makedirs(state)
    r = _run(state, "--today", TODAY)
    assert r.returncode == 0, r.stderr
    assert "Nothing owed" in r.stdout and "Nothing has gone out in 14 days" in r.stdout
    three = r.stdout.split("Next three\n", 1)[1].split("\n\n", 1)[0].splitlines()
    assert len(three) == 3


# ---- the release review's findings (2026-11-02), each with the input that showed it

def test_a_list_rewritten_mid_brief_still_searches_the_persons_own_items(tmp_path):
    import json
    state = _state(tmp_path)
    _run(state, "watch", "add", "Manchester tram strike", "--every", "week")
    _run(state, "--today", "2026-10-26", "--write")
    _run(state, "watch", "write", stdin=json.dumps([{"what": "Salford logistics hiring", "every": "day"}]))
    out = _run(state, "watch", "searches", "--today", "2026-10-26").stdout
    assert "Manchester tram strike October 2026" in out and "Salford logistics hiring" in out


def test_nothing_waits_for_ever_when_there_is_no_room(monkeypatch):
    watch = [{"what": "daily %d" % n, "every": "day"} for n in range(4)] + [
        {"what": "weekly", "every": "week"}, {"what": "monthly", "every": "month"}]
    _with(monkeypatch, watch=watch)
    seen, ran = {}, set()
    for n in range(30):
        day = _DAY + dt.timedelta(days=n)
        q = brief.queries(day, ["Larkspur Retail", "Fernhill Freight"], searched=seen)
        for w in brief.searched_whats(q, watch, day):
            seen[w.lower()] = day
            ran.add(w)
    assert {"weekly", "monthly"} <= ran, ran


def test_a_person_who_added_one_thing_first_still_gets_a_list_written(tmp_path):
    import json
    state = _state(tmp_path)
    p = _person_json(state)
    d = json.load(open(p, encoding="utf-8"))
    d["brief"] = {"leave_out": ["bank", "targets"]}
    json.dump(d, open(p, "w", encoding="utf-8"))
    _run(state, "watch", "add", "Manchester tram strike")
    shown = _run(state, "watch").stdout
    assert "needs writing: none written yet" in shown
    # What they turned off in 4.6 is passed on, so the new list leaves it out.
    assert "leave out: interest rate decisions; news of their target employers" in shown


def test_watching_again_what_was_stopped_works_from_a_chat(tmp_path):
    state = _state(tmp_path)
    _run(state, "watch", "drop", "UK settled status rule changes")
    r = _run(state, "watch", "add", "UK settled status rule changes")
    assert r.returncode == 0 and "UK settled status rule changes" in [w["what"] for w in _watch_of(state)]
    for n in range(8):
        _run(state, "watch", "add", "thing %d" % n)
    full = _run(state, "watch", "add", "one too many")
    assert full.returncode == 2 and "stop one first" in full.stderr


# ------------------------------------------------------------------ the news, 4 November

NEWS_ITEM = ("- A payments firm raises $425M at a higher valuation (Example Business News, 2026-10-28, "
             "https://example.com/news/raise). A point to raise in any interview this month.\n")


def test_the_message_carries_the_news_without_its_links(tmp_path):
    """The brief printed "the first 3 without their links" and then the links (the maintainer,
    2026-11-04): each line keeps its publisher and day, never its link."""
    line = brief.message_news(NEWS_ITEM.strip("- \n"))
    assert "http" not in line and "(Example Business News, 28 Oct)" in line, line
    state = _state(tmp_path)
    _run(state, "--today", "2026-11-04", "--write")
    r = _run(state, "news", "--today", "2026-11-04", stdin=NEWS_ITEM)
    shown = r.stdout.split("for the message", 1)[1] if "for the message" in r.stdout else ""
    assert "Example Business News, 28 Oct" in shown and "https://" not in shown, r.stdout


def test_a_reader_that_brings_nothing_has_the_chat_search_once_itself(tmp_path):
    """The news reader came back with none on 4 and 10 November, while ordinary searches found
    items at once. Only when it brings nothing does the chat search itself, once, reading a
    day from a result's title, text or link; a reader that brought some is the round, never a
    second one (the maintainer, 2026-11-10: a whole extra wait most mornings)."""
    state = _state(tmp_path)
    _run(state, "--today", "2026-11-04", "--write")
    for stdin, args, asks in (("", (), True), (NEWS_ITEM, (), False), ("", ("--again",), False),
                              (NEWS_ITEM * 3, (), False)):
        if stdin == NEWS_ITEM * 3:
            stdin = "".join(NEWS_ITEM.replace("raise)", "raise-%d)" % i) for i in range(3))
        r = _run(state, "news", "--today", "2026-11-04", *args, stdin=stdin)
        said = [ln for ln in r.stdout.splitlines() if ln.startswith("news: only ")]
        assert bool(said) is asks, (args, r.stdout)
        if asks:
            assert "/2026/11/04/" in said[0] and "--again" in said[0] and "2026-10-07" in said[0]
    brief_lines = _run(state, "--today", "2026-11-04").stdout
    assert "today is 2026-11-04" in brief_lines
    prompt = " ".join(open(os.path.join(ROOT, "automation", "prompts", "morning_brief.md"),
                           encoding="utf-8").read().split())
    assert "only when the reader returned nothing" in prompt


def test_the_news_reader_reads_a_day_wherever_a_result_gives_it():
    text = " ".join(open(os.path.join(ROOT, ".claude", "agents", "news-reader.md"), encoding="utf-8").read().split())
    assert "the result shows its own date" not in text
    for where in ("its title or text", "a date in its link", "/2026/11/03/", "counted back from today",
                  "**Today's date**"):
        assert where in text, where
