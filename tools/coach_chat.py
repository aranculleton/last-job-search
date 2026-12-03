#!/usr/bin/env python3
"""A coach chat for one booked, high-stakes interview round (issue 371, item 4).

One chat given to a single round: research, daily coaching and mock interviews, under the
interview standard (`.claude/commands/interview.md`, "The interview standard"), from the
round's own prep files. The person asks for it on the page (the round's "A coach for this
round"), the chat that answers the page starts it, and it is put away after the round by the
daily tidy-up: it is kept only while its round is ahead, and through the day after it for the
debrief (`GRACE_DAYS`), never for the whole process as a campaign chat was. One at a time
(`MAX_LIVE`), so coach chats never pile up.

    python3 tools/coach_chat.py start --interview <int-id> --chat <this chat's id>
    python3 tools/coach_chat.py start "<Company>" [--role "<Role>"] --chat <this chat's id>
    python3 tools/coach_chat.py record --interview <int-id> --coach <the new chat's id>
    python3 tools/coach_chat.py live          # the coach chats the tidy-up keeps today

`start` prints the create_session call to make, then the `record` line to run with the new
chat's id; or one plain line saying why there is none (no round booked, one already has its
coach). The record is `coach.json` in the application's folder: {chat, stage, date, started}.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(_HERE, "network"), _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

COACH_FILE = "coach.json"
TITLE = "Last Job Search · Coach: {company}, {stage}"
GRACE_DAYS = 1        # kept through the day after the round, for the debrief
MAX_LIVE = 1          # one coach chat at a time
PROMPT_FILE = "automation/prompts/coach.md"
STANDARD = ".claude/commands/interview.md"
PREP_FILES = ("outcome.md", "interview_prep.md", "interview_live.json",
              "interview_logistics.json", "job_posting.md")


def _today(today=None) -> dt.date:
    if today:
        return dt.date.fromisoformat(str(today)[:10])
    import person
    return person.today()


def _tracker() -> list:
    import csv_store
    import person
    path = person.state("job_search_tracker.csv")
    return csv_store.read_rows(path) if os.path.exists(path) else []


def _live(row) -> bool:
    import throttle
    st = str(row.get("status") or "").strip().lower()
    return st in throttle.LIVE_PROCESS and st != "offer"


def find_row(rows, company="", role="", interview=""):
    """The live process the round belongs to, by the page's interview id or by employer."""
    import app_model
    import interview_round
    import open_actions
    for row, rid in zip(rows, app_model.tracker_ids(rows)):
        if not _live(row):
            continue
        if interview:
            if interview_round.interview_id("", "", rid) == interview:
                return row
            continue
        if open_actions.company_key(row.get("company")) != open_actions.company_key(company):
            continue
        if role and str(row.get("role") or "").strip().lower() != role.strip().lower():
            continue
        return row
    return None


def booked_round(row, today: dt.date) -> tuple[str, dict]:
    """(the application's folder, its next round booked from today on) or (folder, {})."""
    import interview_pack
    import open_actions
    folder, _files, stages = open_actions.stages(row)
    nxt = interview_pack.next_stage(stages, today.isoformat()) if stages else {}
    if not nxt or not nxt.get("scheduled") or not nxt.get("date") \
            or nxt["date"] < today.isoformat():
        return folder, {}
    return folder, nxt


def load(folder) -> dict:
    try:
        with open(os.path.join(folder, COACH_FILE), encoding="utf-8") as fh:
            got = json.load(fh)
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def kept(rec: dict, today: dt.date) -> bool:
    """Is this coach chat still for a round to come (or its debrief, the day after)?"""
    if not rec.get("chat"):
        return False
    try:
        day = dt.date.fromisoformat(str(rec.get("date") or "")[:10])
    except ValueError:
        return False
    return today <= day + dt.timedelta(days=GRACE_DAYS)


def live_chats(rows=None, today=None) -> dict:
    """{coach chat id: "<company>, <stage>"} for each coach chat whose round is not yet past."""
    import docpaths
    today = _today(today)
    rows = _tracker() if rows is None else rows
    out = {}
    for row in rows:
        if not _live(row):
            continue
        rec = load(docpaths.app_folder(row.get("company"), row.get("role") or ""))
        if kept(rec, today):
            out[str(rec["chat"])] = "%s, %s" % (row.get("company") or "", rec.get("stage") or "")
    return out


def prompt(company, role, stage, day, folder, parent) -> str:
    """What the coach chat is told: one round, the interview standard, its files, and when
    it is put away."""
    import local_path
    rel = local_path.rel(folder) if os.path.isabs(folder) else folder
    files = ", ".join(f"{rel}/{f}" for f in PREP_FILES)
    return "\n".join([
        f"Coach the person for one interview round: {company}, {role}, {stage}, on {day}. "
        f"You were started from their job search page by the chat that answers it ({parent}).",
        "1. python3 tools/app.py start --on \"<your model>\" --tools none, and do what it prints. "
        "Never publish, watch or answer the page.",
        f"2. Read {STANDARD}, \"## The interview standard\": everything here works to it, "
        f"unasked. Then work as {PROMPT_FILE} says, for this round only.",
        f"3. The round's files, read before you say anything about it: {files} (those that "
        "exist), and the page's prep for this round.",
        "4. Once the round has passed and its debrief is recorded (/outcome), you are done: "
        "the daily tidy-up puts this chat away the day after the round.",
    ])


def call(row, stage: dict, folder: str, parent: str) -> dict:
    """The create_session call for the coach chat, the way a job's chat is started."""
    import app
    import app_bug
    import app_listen
    import app_setup
    owner, name = app_setup.origin()
    company, role = str(row.get("company") or ""), str(row.get("role") or "")
    label = str(stage.get("label") or "next round")
    got = {"title": TITLE.format(company=company, stage=label),
           "prompt": prompt(company, role, label, stage.get("date") or "", folder, parent),
           "source_url": f"https://github.com/{owner}/{name}",
           "extra_allowed_tools": list(app.CHILD_TOOLS),
           "permission_mode": app_listen.SESSION_MODE}
    return app_bug.attach_app(got)


def record(folder, chat, stage: dict, today: dt.date) -> str:
    path = os.path.join(folder, COACH_FILE)
    os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"chat": chat, "stage": stage.get("label") or "", "date": stage.get("date") or "",
                   "started": today.isoformat()}, fh, indent=1)
        fh.write("\n")
    return path


def _row_or_say(a, rows):
    row = find_row(rows, a.company or "", a.role or "", a.interview or "")
    if row is None:
        print("coach: there is no live interview process for that. Check the employer's name, "
              "or add the interview first.")
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("start", "record"):
        p = sub.add_parser(name)
        p.add_argument("company", nargs="?", default="")
        p.add_argument("--role", default="")
        p.add_argument("--interview", default="", help="the page's interview id (int-...)")
        p.add_argument("--today", default="")
        if name == "start":
            p.add_argument("--chat", required=True, help="this chat's own id")
        else:
            p.add_argument("--coach", required=True, help="the coach chat's id")
    lv = sub.add_parser("live")
    lv.add_argument("--today", default="")
    a = ap.parse_args(argv)
    today = _today(a.today)
    if a.cmd == "live":
        for chat, what in sorted(live_chats(today=today).items()):
            print(f"{chat}\t{what}")
        return 0
    rows = _tracker()
    row = _row_or_say(a, rows)
    if row is None:
        return 1
    folder, stage = booked_round(row, today)
    if not stage:
        print(f"coach: no round with {row.get('company')} is booked yet. Add its day and time "
              "first; the coach is for one booked round.")
        return 1
    if a.cmd == "record":
        record(folder, a.coach, stage, today)
        print(f"coach: kept. It is put away the day after the {stage.get('label')}.")
        return 0
    named = shown_name(row.get("company"), stage.get("label"))
    mine = load(folder)
    if kept(mine, today) and mine.get("stage") == stage.get("label"):
        print(f"coach: this round already has its coach, '{named}' in Claude ({mine['chat']}). "
              "Say so in one line, and start no other.")
        return 1
    others = {c: w for c, w in live_chats(rows, today).items() if c != mine.get("chat")}
    if len(others) >= MAX_LIVE:
        print("coach: one coach is already at work, for " + "; ".join(others.values())
              + ". It is put away the day after that round; then this one can start.")
        return 1
    print("1. create_session " + json.dumps(call(row, stage, folder, a.chat), ensure_ascii=False))
    company = str(row.get("company") or "").replace('"', "'")
    print(f"2. python3 tools/coach_chat.py record \"{company}\" --role \"{row.get('role') or ''}\" "
          "--coach <the new chat's id, from the create_session result>")
    print("3. Answer under the interview's card in one line: \"Your coach for this round is "
          f"ready in Claude, named '{named}', until the day after the interview.\" A refused or "
          "failed create_session is not made again: answer that the coaching carries on right "
          "here, under the card.")
    return 0


def shown_name(company, stage) -> str:
    """The coach's name as the person sees it in Claude: its title after the app's name."""
    title = TITLE.format(company=company or "", stage=stage or "next round")
    return title.split(" · ", 1)[1]


if __name__ == "__main__":
    raise SystemExit(main())
