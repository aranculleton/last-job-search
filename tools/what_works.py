#!/usr/bin/env python3
"""What has worked for this person, read from what already happened.

The search already records every result that matters: the tracker knows which
applications reached an interview, and the message log knows which messages drew
a reply. Nothing read it back. So a person had to say "write it like the one Sam
answered" or "use the CV that got me the interview" every time, and the search
learned nothing from its own record.

This reads it back. It is counting, not a model: no call to anything, no state
of its own, nothing to fall out of step. Every number is derived from
`job_search_tracker.csv`, `network_threads.csv`, `network_contacts.csv` and the
draft each application was rendered from (`documents/applications/<slug>/draft.json`),
so recording a result is all it takes for the next draft to use it.

    python3 tools/what_works.py brief messages [--route R] [--channel C] [--tier T]
    python3 tools/what_works.py brief documents
    python3 tools/what_works.py brief search
    python3 tools/what_works.py brief interviews
    python3 tools/what_works.py event --contact <contact_id>
    python3 tools/what_works.py event --company "<employer>"
    python3 tools/what_works.py rates [--by channel|sector|fit_band|role_type]

- `brief messages` is read before a networking message is drafted: the reply rate,
  any difference clear enough not to be chance, and the messages that drew a
  reply, closest to the one being drafted first. The drafting step matches their
  shape (length, opening move, the question asked), never their words.
- `brief documents` is read before /apply drafts: the applications that reached an
  interview, with the summary and the bullets their resume used. Those bullets
  also get a small lift in `tools/allocate.py` (`WIN_BONUS`), so a resume that
  worked shapes the next one without anybody asking.
- `brief search` is the interview rate by fit band, route and channel: whether the
  scores are predicting anything.
- `brief interviews` is how far applications get (a screen, a technical or second
  round, a final, an offer), from the stages /outcome ticks in each outcome.md,
  and from the question bank /outcome keeps: the questions asked more than once
  and the stories that landed. /interview reads it before building a pack.
- `event` is the one-line audit run when a result arrives (/outcome, a reply logged
  by /reply): what this result had, and what the rates are now.
- `rates` is the interview rate of each channel, sector, fit band or role type with
  the number it rests on, as JSON: what /html-report draws, instead of counts.

Small numbers lie, so a difference is reported only when both groups have at
least `MIN_GROUP` decided cases and the gap is unlikely to be chance: Fisher's
exact test, at 5% shared across every comparison the brief made (`clear`). Until
then it says so, and shows the examples alone.
Every brief is a few lines: it is read before drafting, so it is kept cheap.
"""

from __future__ import annotations

import argparse
import datetime as dt
import functools
import glob
import json
import math
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.join(_HERE, "network"))

import dates  # noqa: E402
import docpaths  # noqa: E402
import person  # noqa: E402
import throttle  # noqa: E402
from company_key import key as company_key  # noqa: E402

# A message is decided once it has a reply, or once this many days have passed
# without one. Before that it is waiting, and counting it as a failure would make
# every new batch look like a bad one.
REPLY_WAIT_DAYS = 14
# An application still `applied` after this many days is counted as unanswered:
# the throttle's own number, which `tools/followups.py` stops chasing at too.
SILENT_DAYS = throttle.SILENCE_DAYS
# The smallest group a rate is compared on. Below about twenty decided cases a
# group's rate swings by tens of points on one result, so a difference read from
# it is mostly the luck of who answered.
MIN_GROUP = 20
# The chance of calling noise a clear difference that a whole brief may take, split
# across every comparison it makes (`differences`).
ALPHA = 0.05
# The old two-proportion rule's |z|, kept for any test that names it; nothing reads it.
CLEAR_Z = 1.96
EXEMPLARS = 3
EXEMPLAR_CHARS = 500

# The tracker's own vocabulary (throttle.py), never a copy of it.
WIN = throttle.REACHED_INTERVIEW
LOSS = throttle.LOST

_ROUTE_GROUP = (("alumni", "alumni"), ("referral", "warm intro"), ("mutual", "warm intro"),
                ("intro", "warm intro"), ("inbound", "inbound"), ("job_posting", "named on a posting"),
                ("hiring_team", "named on a posting"), ("community", "community"), ("cold", "cold"))


def _today(value=None) -> dt.date:
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(value) if value else dt.date.today()


def _date(value):
    return dates.as_date(value, iso_only=True)


def _csv(path: str) -> list[dict]:
    """The rows, through csv_store.read_rows, the one state-file reader: a conflicted file
    is refused, and a short row's missing cells read as blanks, never None."""
    import csv_store
    try:
        return csv_store.read_rows(path)
    except OSError:
        return []


def route_group(route: str) -> str:
    r = str(route or "").strip().lower()
    for stem, group in _ROUTE_GROUP:
        if stem in r:
            return group
    return r or "not recorded"


def length_group(text: str) -> str:
    n = len(text)
    if not n:
        return ""
    return "under 200 characters" if n < 200 else "200-300 characters" if n <= 300 \
        else "over 300 characters"


_length_group = length_group  # the module's own name for it; other modules call length_group


def _rate(hit: int, n: int) -> str:
    return "%d of %d (%d%%)" % (hit, n, round(100 * hit / n)) if n else "none yet"


def fisher_p(a_hit: int, a_n: int, b_hit: int, b_n: int) -> float:
    """Fisher's exact test, two-sided: how often two groups sharing one rate split at
    least this unevenly by chance. Counted exactly from the hypergeometric weights, with
    no approximation, which is what small groups need (written here; stdlib only)."""
    a_hit, a_n, b_hit, b_n = (max(0, int(x)) for x in (a_hit, a_n, b_hit, b_n))
    if not a_n or not b_n:
        return 1.0
    k, n = a_hit + b_hit, a_n + b_n

    def weight(x):
        return math.comb(a_n, x) * math.comb(b_n, k - x)
    seen = weight(a_hit)
    tail = sum(w for w in (weight(x) for x in range(max(0, k - b_n), min(a_n, k) + 1))
               if w <= seen)
    return min(1.0, tail / math.comb(n, k))


def clear(a_hit: int, a_n: int, b_hit: int, b_n: int, comparisons: int = 1) -> bool:
    """Is the gap between two rates unlikely to be chance? Both groups at MIN_GROUP.

    Fisher's exact test at ALPHA divided by `comparisons`, the number of pairs the
    caller looked at to find this one. Taking the best and the worst group of several
    features and testing them as if they were the only pair called noise a clear
    difference in a third of briefs where every group had the same true rate.
    """
    if a_n < MIN_GROUP or b_n < MIN_GROUP:
        return False
    return fisher_p(a_hit, a_n, b_hit, b_n) < ALPHA / max(1, int(comparisons))


def differences(cases: list[dict], features: tuple[str, ...], what: str) -> list[str]:
    """One line per feature whose best and worst groups differ clearly.

    Every pair of big groups in every feature counts as a comparison made, because the
    best and the worst are picked from all of them, and `clear` is asked to hold the
    gap to that many.
    """
    tested = []
    for f in features:
        groups: dict[str, list[int]] = {}
        for c in cases:
            v = c.get(f)
            if v:
                g = groups.setdefault(v, [0, 0])
                g[0] += 1 if c["won"] else 0
                g[1] += 1
        big = [(v, h, n) for v, (h, n) in groups.items() if n >= MIN_GROUP]
        if len(big) >= 2:
            tested.append((f, big))
    comparisons = sum(len(big) * (len(big) - 1) // 2 for _f, big in tested)
    out = []
    for f, big in tested:
        best = max(big, key=lambda x: (x[1] / x[2], x[2]))
        worst = min(big, key=lambda x: (x[1] / x[2], -x[2]))
        if best is not worst and clear(best[1], best[2], worst[1], worst[2], comparisons):
            out.append("By %s: %s %s %s; %s %s %s." % (
                f.replace("_", " "), best[0], what, _rate(best[1], best[2]),
                worst[0], what, _rate(worst[1], worst[2])))
    return out


# ------------------------------------------------------------------ messages

def message_cases(contacts: list[dict], threads: list[dict], today=None) -> list[dict]:
    """Every message sent before a reply came, each marked won, lost or waiting.

    Per contact, oldest first: until the first inbound row that says something,
    every outbound row is an attempt, the first an opener and the rest nudges.
    The reply is credited to the last attempt before it. After the first reply
    the conversation is live and its messages are not counted: they answer
    somebody, they do not open anything.
    """
    import state
    today = _today(today)
    by_id = {str(c.get("contact_id") or "").strip(): c for c in contacts}
    rows: dict[str, list[dict]] = {}
    for r in threads:
        rows.setdefault(str(r.get("contact_id") or "").strip(), []).append(r)
    cases = []
    for cid, mine in rows.items():
        if not cid:
            continue
        contact = by_id.get(cid, {})
        attempts: list[dict] = []
        replied_on = None
        for r in state._ordered(mine):
            if state.said_something(r):
                replied_on = state.as_date(r.get("date"))
                break
            # A bare connection request says nothing, so it neither wins nor
            # loses: on a free account the message follows the acceptance, and
            # that message is the opener. A withdrawn request reached nobody.
            if state._direction(r) == "out" and not state.is_call(r) \
                    and not state.is_withdrawal(r) \
                    and state._scenario(r) not in state.MID_CONVERSATION and not (
                    state.channel_of(r) == "connection"
                    and not str(r.get("full_text") or "").strip()
                    and not str(r.get("summary") or "").strip()):
                attempts.append(r)
        for i, r in enumerate(attempts):
            sent = state.as_date(r.get("date"))
            last = i == len(attempts) - 1
            won = bool(last and replied_on)
            waiting = (not won and last and not replied_on
                       and (sent is None or (today - sent).days < REPLY_WAIT_DAYS))
            if waiting:
                continue
            text = " ".join(str(r.get("full_text") or "").split())
            cases.append({
                "contact_id": cid, "name": contact.get("name") or cid,
                "company": contact.get("company", ""), "date": sent.isoformat() if sent else "",
                "attempt": "opener" if i == 0 else "follow-up",
                "route": route_group(contact.get("route")),
                "found_via": str(contact.get("found_via") or "").strip() or "not recorded",
                "channel": state.channel_of(r) or "not recorded",
                "tier": ("tier %s" % str(contact.get("tier")).strip())
                if str(contact.get("tier") or "").strip() else "",
                "length": _length_group(text),
                "question": ("asks a question" if "?" in text else "no question") if text else "",
                "text": text, "summary": " ".join(str(r.get("summary") or "").split()),
                "won": won,
                "days_to_reply": (replied_on - sent).days if won and sent and replied_on else None,
            })
    return cases


def _closeness(c: dict, route=None, channel=None, tier=None) -> tuple:
    score = ((2 if channel and c["channel"] == channel else 0)
             + (2 if route and c["route"] == route_group(route) else 0)
             + (1 if tier and c["tier"] == "tier %s" % tier else 0))
    return (score, bool(c["text"]), c["date"])


_CHANNEL_NAMES = {"connection": "connection note", "inmail": "InMail", "email": "email",
                  "message": "message", "intro": "introduction",
                  "open_profile": "Open Profile message"}


def _channel_name(channel: str) -> str:
    return _CHANNEL_NAMES.get(channel, channel)


def _after(days) -> str:
    if days is None:
        return ""
    return " the same day" if days == 0 else " after %d day%s" % (days, "" if days == 1 else "s")


def _clip(text: str) -> str:
    return text if len(text) <= EXEMPLAR_CHARS else text[:EXEMPLAR_CHARS - 3].rstrip() + "..."


def brief_messages(contacts, threads, today=None, route=None, channel=None, tier=None) -> str:
    cases = message_cases(contacts, threads, today)
    openers = [c for c in cases if c["attempt"] == "opener"]
    follow = [c for c in cases if c["attempt"] == "follow-up"]
    if not openers:
        return ""
    won = [c for c in cases if c["won"]]
    lines = ["What has worked, from your own messages (counted from network_threads.csv):",
             "- First messages answered: %s%s." % (
                 _rate(sum(c["won"] for c in openers), len(openers)),
                 "; follow-ups answered: " + _rate(sum(c["won"] for c in follow), len(follow))
                 if follow else "")]
    found = differences(openers, ("route", "found_via", "channel", "tier", "length", "question"),
                        "answered")
    lines += ["- " + d for d in found] or [
        "- No difference is clear yet (each group needs %d decided messages and a gap "
        "unlikely to be chance)." % MIN_GROUP]
    shown = [c for c in won if c["text"]]
    if shown:
        lines.append("Messages that drew a reply, closest to this one first. Match their shape "
                     "(length, opening move, the question), never their words or their facts:")
        for c in sorted(shown, key=lambda c: _closeness(c, route, channel, tier),
                        reverse=True)[:EXEMPLARS]:
            lines.append("  %s, %s, %s route, %d characters, answered%s: \"%s\"" % (
                c["date"], _channel_name(c["channel"]), c["route"], len(c["text"]),
                _after(c["days_to_reply"]), _clip(c["text"])))
    elif won:
        lines.append("- The messages that drew replies were logged without their text, so there "
                     "is no example to show. Logging the full text of each message sent fixes it.")
    return "\n".join(lines)


def event_contact(contacts, threads, contact_id: str, today=None) -> str:
    every = message_cases(contacts, threads, today)
    hit = next((c for c in every if c["contact_id"] == contact_id and c["won"]), None)
    if not hit:
        return ""
    openers = [c for c in every if c["attempt"] == "opener"]
    same = [c for c in openers if c["route"] == hit["route"]]
    shape = ", ".join(x for x in (_channel_name(hit["channel"]), hit["route"] + " route",
                                  hit["length"], hit["question"]) if x)
    keep = ("It is now an example the next message like it is drafted against."
            if hit["text"] else "Its text was not logged, so it cannot be an example; log the "
            "full text of what was sent.")
    return "%s answered your %s of %s%s (%s). %s First messages on the %s route: %s answered." % (
        hit["name"], "first message" if hit["attempt"] == "opener" else "follow-up",
        hit["date"] or "an unrecorded date", _after(hit["days_to_reply"]), shape, keep,
        hit["route"], _rate(sum(c["won"] for c in same), len(same)))


# ------------------------------------------------------------------ applications

def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


_norm = norm  # the module's own name for it; other modules call norm


def drafts(root: str | None = None) -> list[dict]:
    """Every kept draft object, from documents/applications/*/draft.json."""
    root = root or person.state()
    out = []
    for path in sorted(glob.glob(os.path.join(glob.escape(root), "documents", "applications",
                                              "*", "draft.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            continue
        for d in data if isinstance(data, list) else [data]:
            if isinstance(d, dict):
                out.append(dict(d, _path=os.path.relpath(path, root).replace(os.sep, "/")))
    return out


def draft_for(row: dict, kept: list[dict]) -> dict | None:
    """The draft a tracker row was sent with: its file's abbreviation, else the same role.

    Never another role's draft. With one draft at an employer it used to be
    taken whatever its role, so a later, never-sent draft for a different role
    was credited with the interview the earlier application won, and the
    allocator lifted bullets that employer never saw.
    """
    if throttle.is_process(row):
        return None          # nothing was sent: a draft for the same role never went
    k = company_key(row.get("company"))
    at = [d for d in kept if company_key(d.get("company")) == k]
    # The profile's own filename pattern. A bare "_(...)\.tex" took everything
    # after the first underscore of the name ("Ellis_CV_Larkspur"), so no draft
    # was ever found by its abbreviation.
    m = docpaths.resume_name_rx().search(str(row.get("cv_file") or ""))
    if m:
        by_abbr = [d for d in at if str(d.get("abbr") or "").lower() == m.group(1).lower()]
        if by_abbr:
            return by_abbr[-1]
    same = [d for d in at if _norm(d.get("role")) == _norm(row.get("role"))]
    return same[-1] if same else None


def _fit_band(value) -> str:
    try:
        n = float(str(value).strip())
    except ValueError:
        return ""
    return "fit 75+" if n >= 75 else "fit 60-74" if n >= 60 else "fit under 60"


# An interview is a fact about the past: a row that reached one and was later
# rejected reached it all the same. /outcome updates the status in place, so a
# rejection after the interview read as "did not reach an interview" and every
# interview that ended in a no vanished from what this learns from. The notes
# (/outcome appends a dated note) or the application's outcome.md say it happened.
# An interview as an event, never the bare word: "do not claim it in interview"
# and "two days onsite" are advice and a work pattern, and both read as one.
_REACHED = re.compile(
    r"(?<!no )(?<!not )\b(?:interviewed|invited to (?:an? )?interview|interview "
    r"(?:invite|invitation|scheduled|booked|held|done|completed|stage|round|with|on \d)"
    r"|(?:phone|recruiter|hiring manager|technical|first|second|final) (?:screen|interview)"
    r"|screening call|(?:first|second|third|final) round)\b", re.I)


def outcome_md(row: dict) -> str:
    """The application's outcome.md, or "" when it has none."""
    try:
        import docpaths
        folder = docpaths.app_folder(row.get("company"), row.get("role") or "")
        with open(os.path.join(folder, "outcome.md"), encoding="utf-8") as fh:
            return fh.read()
    except Exception:
        return ""


def reached_interview(row: dict, root: str | None = None) -> bool:
    status = str(row.get("status") or "").strip().lower()
    if status in WIN:
        return True
    if _REACHED.search(str(row.get("notes") or "")):
        return True
    text = outcome_md(row)
    return "- [x]" in text.lower() or "interview_only" in text


def application_cases(tracker: list[dict], today=None) -> list[dict]:
    """Every sent application with a result: reached an interview or did not.

    A row a later row for the same role has superseded is not a second
    application. The tracker appends rather than edits, so "applied" on the 1st
    and "interview" on the 20th were counted as one loss, once the first had sat
    quiet for SILENT_DAYS, and one win.
    """
    import followups
    today = _today(today)
    later = followups.superseded(tracker)
    cases = []
    for r in tracker:
        if id(r) in later or throttle.is_process(r):
            continue        # a process with no application is not an application's result
        status = str(r.get("status") or "").strip().lower()
        applied = _date(throttle.applied_on(r))
        if status in WIN or (status in LOSS and reached_interview(r)):
            won = True
        elif status in LOSS or (status == "applied" and applied
                                and (today - applied).days >= SILENT_DAYS):
            won = False
        else:
            continue
        cases.append({"row": r, "won": won, "status": status,
                      "company": r.get("company", ""), "role": r.get("role", ""),
                      "date": applied.isoformat() if applied else "",
                      "fit_band": _fit_band(r.get("fit_rating")),
                      "channel": " ".join(str(r.get("channel") or "").lower().split()),
                      "role_type": " ".join(str(r.get("role_type") or "").lower().split()),
                      "sector": " ".join(str(r.get("sector") or "").lower().split())})
    return cases


def _waiting(tracker, today) -> int:
    import followups
    today = _today(today)
    later = followups.superseded(tracker)
    return sum(1 for r in tracker if str(r.get("status") or "").strip().lower() == "applied"
               and id(r) not in later
               and _date(throttle.applied_on(r))
               and (today - _date(throttle.applied_on(r))).days < SILENT_DAYS)


def brief_documents(tracker, kept, today=None) -> str:
    cases = application_cases(tracker, today)
    if not cases:
        return ""
    wins = [c for c in cases if c["won"]]
    lines = ["What has worked, from your own applications (counted from job_search_tracker.csv):",
             "- Reached an interview: %s; %d sent in the last %d days not counted yet." % (
                 _rate(len(wins), len(cases)), _waiting(tracker, today), SILENT_DAYS)]
    if not wins:
        lines.append("- No interview on record yet, so there is nothing to copy: draft on the "
                     "defaults.")
        return "\n".join(lines)
    lines.append("Applications that reached an interview. Read the resume and letter before "
                 "drafting a similar role, and match what they did, never their facts:")
    for c in sorted(wins, key=lambda c: c["date"], reverse=True)[:EXEMPLARS]:
        r, d = c["row"], draft_for(c["row"], kept)
        files = ", ".join(f for f in (r.get("cv_file"), r.get("cover_letter_file")) if f)
        lines.append("  %s, %s at %s (%s%s%s)%s" % (
            c["date"], c["role"], c["company"], c["status"],
            ", " + c["fit_band"] if c["fit_band"] else "",
            ", " + c["channel"] if c["channel"] else "",
            ": " + files if files else ": no resume or letter on record"))
        if d:
            if d.get("summary"):
                lines.append("    summary: \"%s\"" % _clip(" ".join(str(d["summary"]).split())))
            used = [b for j in d.get("jobs") or [] for b in j.get("bullets") or []]
            if used:
                lines.append("    bullets: %s" % ", ".join(used))
    return "\n".join(lines)


def brief_search(tracker, today=None) -> str:
    cases = application_cases(tracker, today)
    if not cases:
        return ""
    found = differences(cases, ("fit_band", "channel", "role_type", "sector"), "reached interview")
    head = "Interviews from your applications: %s." % _rate(sum(c["won"] for c in cases), len(cases))
    if not found:
        return head + (" Too few results yet to say which kinds of role or route do better "
                       "(each group needs %d decided applications)." % MIN_GROUP)
    return "\n".join([head] + ["- " + d for d in found])


def event_company(tracker, kept, company: str, today=None, role: str = "") -> str:
    """The audit line for the result /outcome just recorded at this employer.

    The row is the one named by `role`, else the employer's latest row that
    reached an interview, else its latest row. Taking the last row alone said
    nothing at an employer with two applications when the earlier one won.
    """
    k = company_key(company)
    rows = [r for r in tracker if company_key(r.get("company")) == k]
    if not rows:
        return ""
    cases = application_cases(tracker, today)
    named = [r for r in rows if role and _norm(r.get("role")) == _norm(role)]
    won = [r for r in rows if reached_interview(r)]
    row = (named or won or rows)[-1]
    status = str(row.get("status") or "").strip().lower()
    rate = "Interviews so far: %s." % _rate(sum(c["won"] for c in cases), len(cases))
    if not reached_interview(row):
        return rate
    if throttle.is_process(row):
        return ("%s at %s (%s), a process with no application%s: nothing was sent, so it "
                "teaches the documents nothing. %s" % (
                    ("interview" if status not in WIN else status).replace("_", " ").capitalize(),
                    row.get("company"), row.get("role") or "role not recorded",
                    " (%s)" % " ".join(str(row.get("channel") or "").split())
                    if row.get("channel") else "", rate))
    if status not in WIN:
        status = "interview"
    d = draft_for(row, kept)
    how = ", ".join(x for x in (_fit_band(row.get("fit_rating")),
                                " ".join(str(row.get("channel") or "").split())) if x)
    files = [f for f in (row.get("cv_file"), row.get("cover_letter_file")) if f]
    if d:
        keeps = ("Its resume and letter are now examples /apply reads before drafting, and the "
                 "%d bullets it used get a small lift in the allocator."
                 % len({b for j in d.get("jobs") or [] for b in j.get("bullets") or []}))
    elif files:
        keeps = ("Its resume and letter are now examples /apply reads before drafting (%s)."
                 % ", ".join(files))
    else:
        keeps = ("Neither its resume nor its letter is on record, so there is nothing to learn "
                 "from it beyond the count.")
    return "%s at %s (%s)%s. %s %s" % (status.replace("_", " ").capitalize(), row.get("company"),
                                       row.get("role") or "role not recorded",
                                       ", from a " + how + " application" if how else "", keeps, rate)


# ------------------------------------------------------------------ interviews

# How far an application got, in the four steps a process has whatever each
# employer calls them. An interview that is none of the other three (technical,
# case, take-home, hiring manager, second round) is the middle step.
STEPS = ("screen", "technical", "final", "offer")
STEP_WORDS = {"screen": "a screen", "technical": "a technical or second round",
              "final": "a final", "offer": "an offer"}
_STEP_RX = (
    ("offer", re.compile(r"\boffer\b", re.I)),
    ("final", re.compile(r"\b(?:final|panel|on-?site|last round|assessment cent(?:re|er))\b", re.I)),
    ("screen", re.compile(r"\b(?:phone|recruiter|screen\w*|hr|talent|intro\w*)\b", re.I)),
)
# `- [x] Phone screen (2026-03-10)` once held, and before it, as /outcome writes a
# booked stage, `- [ ] Phone screen (scheduled 2026-03-10, with Head of Planning)`.
_STAGE_LINE = re.compile(r"^\s*[-*]\s*\[( |x|X)\]\s*(.+?)\s*$")
# A time after the date is read past: `register_process` and a hand-written line both
# wrote "(scheduled 2026-10-27 10:00, with ...)", and the stage read back with no date, so
# no "no pack yet" and no thank-you reminder ever reached the due list (networking audit,
# 2026-10-25).
# Written when it is booked (4.7), never guessed from the label's words: "due" for something
# to finish by the day (an online test), its length ("45 min"), and its zone as the time
# zone's own name ("America/Toronto") as well as the invite's word (EST).
# A stage ticked by hand says it was held: "(done 2026-11-23 16:00 Europe/London, 60 min, with
# ...)", "held" or "had", and read as undated it lost its day, who and how long (issue 369).
# Who it is with may carry its own brackets ("with Juno Castellan (recruiter)"): read to the
# first ")", the name lost its closing bracket on the pack's header (2026-11-11).
_STAGE_WHEN = re.compile(r"\((?:(?P<sched>scheduled\s+)|(?P<due>due\s+)|(?:done|held|had)(?:\s+on)?\s+)?"
                         r"(?P<date>\d{4}-\d{2}-\d{2})"
                         r"(?:,?\s*(?:at\s+)?(?P<time>\d{1,2}(?:[:.]\d{2})?\s*"
                         r"(?:[ap]\.?m\.?)?)(?:\s*(?-i:(?P<zone>[A-Z]{2,5}\b|[A-Z][A-Za-z_]+(?:/[A-Za-z0-9_+-]+)+)))?(?=\s*[,)]))?"
                         r"(?:\s*,\s*(?P<minutes>\d{1,3})\s*min\w*)?"
                         r"(?:\s*,\s*on\s+(?P<place>[^,)]+?))?"
                         r"(?:\s*,\s*(?P<tentative>not confirmed(?: yet)?))?"
                         r"(?:\s*,\s*with\s+(?P<with>(?:[^()]|\([^()]*\))*))?\)", re.I)


# An invitation that offers several days and leaves the choice to the person: `- [ ] Initial
# round (offered 2026-11-12, 2026-11-13; reply by 2026-11-04, with the recruiter)`. It was
# read as one day, or none, and the choice reached no list at all (the audit, 2026-11-03).
_STAGE_OFFERED = re.compile(r"\(offered\s+(?P<days>\d{4}-\d{2}-\d{2}(?:\s*,\s*\d{4}-\d{2}-\d{2})*)"
                            r"(?:\s*;\s*reply by\s+(?P<reply>\d{4}-\d{2}-\d{2}))?"
                            r"(?:\s*,\s*with\s+(?P<with>(?:[^()]|\([^()]*\))*))?\)", re.I)


def clock(text) -> str:
    """A stage's time as written ("10:00", "2pm", "2.30 p.m."), as HH:MM on a 24-hour clock,
    or "" when it is not one."""
    m = re.fullmatch(r"\s*(\d{1,2})(?:[:.](\d{2}))?\s*(?:([ap])\.?m\.?)?\s*", str(text or ""),
                     re.I)
    if not m:
        return ""
    h, mi, half = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").lower()
    if half == "p" and h < 12:
        h += 12
    elif half == "a" and h == 12:
        h = 0
    return "%02d:%02d" % (h, mi) if h < 24 and mi < 60 else ""


def stage_step(label: str) -> str:
    """The step one stage label stands for: one of STEPS."""
    for step, rx in _STEP_RX:
        if rx.search(str(label or "")):
            return step
    return "technical"


# A stage written by hand as a heading: "## Round 1 - 2026-09-10 - Recruiter screen", "## Technical interview - 2026-10-02", "### Stage 2: 2026-10-09 (panel)".
_STAGE_HEAD = re.compile(
    r"^#{2,3}\s*(?:(?:round|stage|interview)\s*\d+\s*[-\u2013:]\s*)?"
    r"(?:(?P<d1>\d{4}-\d{2}-\d{2})\s*[-\u2013:]\s*(?P<l1>.+?)"
    r"|(?P<l2>.+?)\s*[-\u2013:]\s*(?P<d2>\d{4}-\d{2}-\d{2})(?:\s*[-\u2013:(].*)?)\s*$", re.I)


def _heading_stages(text: str, today: str) -> list[dict]:
    """Stages from an outcome.md written by hand, one heading per round with its date.
    A date before today was held; today or later is booked."""
    out = []
    for line in str(text or "").splitlines():
        m = _STAGE_HEAD.match(line)
        if not m:
            continue
        date = m.group("d1") or m.group("d2")
        label = re.sub(r"\s+", " ", (m.group("l1") or m.group("l2") or "")).strip(" -:\u2013")
        if not label or label.lower().startswith(("notes", "owed", "what ", "still ")):
            continue
        held = date < today
        out.append({"label": label, "step": stage_step(label), "done": held, "date": date,
                    "scheduled": not held, "with": "", "time": "", "zone": "", "kind": "",
                    "minutes": 0, "offered": [], "reply_by": "", "place": "",
                    "tentative": False, "format": ""})
    return out


def outcome_stages(text: str, today: str = "") -> list[dict]:
    """Each stage line under "Interview stages reached" in an outcome.md.

    {label, step, done, date, scheduled, with, time, zone, tentative}: `done` is the box ticked,
    `scheduled` a stage booked and not yet held, `with` who it is with, `time` its hour
    where the line gives one (HH:MM, `clock`) and `zone` the zone written beside it. An outcome.md
    written by hand, with a dated heading per round and no checklist, is read from its
    headings: one such file gave the interview pack no stages at all.
    """
    whole = str(text or "")
    lines = whole.splitlines()
    lo, hi = 0, len(lines)
    for i, ln in enumerate(lines):
        if _STAGES_HEAD.match(ln):
            lo = i + 1
            hi = next((j for j in range(lo, len(lines)) if re.match(r"##\s", lines[j])),
                      len(lines))
            break
    out, used, under = [], set(), None
    for i in range(lo, hi):
        line = lines[i]
        hit = _STAGE_LINE.match(line)
        if not hit:
            # The round's format, kept under its line ("  - Format: in person, in Chicago"):
            # where it names another city, a time with no zone is that city's (issue 369).
            # Read as people write it, with no indent or no bullet too: only "  - Format:"
            # was read, and a round in person five days away showed no format, no one to
            # meet and no address (the maintainer's copy, 2026-12-09). A heading ends the
            # lines under a stage.
            if _HEADING.match(line):
                under = None
                continue
            got = format_line(line)
            if got and under is not None and not under["format"] \
                    and not _for_another_round(got[1], under["label"]):
                under["format"] = got[0]
                used.add(i)
            continue
        text_ = hit.group(2)
        when = _STAGE_WHEN.search(text_)
        offer = None if when else _STAGE_OFFERED.search(text_)
        # A box that names no round is a note, never a stage: "Paused until they knew"
        # ticked read as a technical interview held (issue 369). A line booked with its day
        # is a round in any language ("Entretien technique (scheduled ...)").
        named = text_[:(when or offer).start()] if (when or offer) else text_
        if (not (when or offer) and not _ROUND_WORD.search(named)) or _NOTE_START.match(named):
            continue
        if offer:
            label = text_[:offer.start()].strip()
            out.append({"label": label, "step": stage_step(label),
                        "done": hit.group(1).lower() == "x", "date": "", "scheduled": True,
                        "kind": "", "minutes": 0,
                        "with": " ".join((offer.group("with") or "").split()), "time": "",
                        "zone": "", "place": "", "tentative": False, "format": "",
                        "offered": re.findall(r"\d{4}-\d{2}-\d{2}", offer.group("days")),
                        "reply_by": offer.group("reply") or ""})
            under = out[-1]
            continue
        label = (text_[:when.start()] if when else re.sub(r"\(.*?\)", "", text_)).strip()
        out.append({"label": label, "step": stage_step(label), "offered": [], "reply_by": "",
                    "done": hit.group(1).lower() == "x",
                    "date": when.group("date") if when else "",
                    "scheduled": bool(when and (when.group("sched") or when.group("due"))),
                    "kind": ("test" if when.group("due") else "meeting") if when and
                    (when.group("due") or when.group("minutes")) else "",
                    "minutes": int(when.group("minutes")) if when and when.group("minutes") else 0,
                    "with": " ".join((when.group("with") or "").split()) if when else "",
                    "time": clock(when.group("time")) if when else "",
                    "zone": (when.group("zone") or "") if when else "",
                    "place": " ".join((when.group("place") or "").split()) if when else "",
                    # Asked for, and not confirmed by them yet (2026-11-05): "not confirmed yet".
                    "tentative": bool(when and when.group("tentative")), "format": ""})
        under = out[-1]
    stages = _one_line_a_round(out) or _heading_stages(whole, today or dt.date.today().isoformat())
    _formats_elsewhere(lines, used, stages)
    for s in stages:
        _from_format(s)
    return stages


_STAGES_HEAD = re.compile(r"^##\s*Interview stages reached\s*$", re.I)
_HEADING = re.compile(r"^[ \t]*#{1,6}[ \t]+(.*?)[ \t#]*$")
_ISO_DAY = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
# A round's Format line as people write it: "  - Format: ..." as `interview_pack.py book`
# writes it, and "- Format: ...", "Format: ...", "**Format:** ...", "Format - ...", or one
# that names its round ("Second round format: ..."). One that names something else ("CV
# format: PDF") is no round's.
FORMAT_LINE = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+)?(?:[*_]{1,2})?(?P<named>[^\s:*_#\[][^:*_\n]{0,48}?[ \t]+)?"
    r"format(?:[*_]{1,2})?(?:[ \t]*:|[ \t]+[-\u2013\u2014][ \t])(?:[*_]{1,2})?[ \t]*"
    r"(?P<text>\S.*?)[ \t]*$", re.I)
# "Format:" after a sentence of the same line: "- 2026-12-02: Second round booked. Format: in
# person, ...".
_FORMAT_INLINE = re.compile(r"(?:[.;:]|\s[-\u2013\u2014])[ \t]+(?:\*\*|__)?Format(?:\*\*|__)?:"
                            r"(?:\*\*|__)?[ \t]*(?P<text>\S.*?)[ \t]*$")


def format_line(line) -> tuple | None:
    """(what a Format line of an outcome.md says the round is, the words before it that may
    name its round, else ""), or None for a line that is no round's Format line."""
    line = str(line or "")
    if _STAGE_LINE.match(line):
        return None
    m = FORMAT_LINE.match(line)
    if m:
        named = " ".join((m.group("named") or "").split())
        if named and not _ROUND_WORD.search(named):
            return None
        return " ".join(m.group("text").split()), named
    m = _FORMAT_INLINE.search(line)
    if m:
        return " ".join(m.group("text").split()), " ".join(line[:m.start()].split())
    return None


def names_round(text, label) -> bool:
    """Do these words name this round: by its name ("Second round logistics" names "Second
    round"), or the same round under another ("Round 2")?"""
    t, l_ = norm(text), norm(label)
    if not t or not l_:
        return False
    if (" %s " % l_) in (" %s " % t):
        return True
    key = _round_of(label)
    return bool(key) and _round_of(text) == key


def _for_another_round(named, label) -> bool:
    """Do the words before a Format line name a round other than this one?"""
    key = _round_of(named)
    return bool(key) and not names_round(named, label)


def _formats_elsewhere(lines, used, stages) -> None:
    """A round's Format line kept anywhere else in its outcome.md, for a round whose own line
    has none under it: a line that names the round ("Second round format: ..."), then one under
    a heading that names it ("## Second round"), then one under no round at all, for the one
    round not held yet, where it was written after the last round held (the day of the note it
    sits in). One that could be an earlier round's is never taken for the next."""
    if not stages:
        return
    found, heading, day = [], "", ""
    for i, line in enumerate(lines):
        h = _HEADING.match(line)
        if h:
            heading = h.group(1)
            day = (_ISO_DAY.findall(heading) or [""])[-1]
            continue
        here = _ISO_DAY.findall(line)
        day = here[-1] if here else day
        got = None if i in used else format_line(line)
        if got:
            found.append({"text": got[0], "named": got[1], "heading": heading, "day": day})
    if not found:
        return
    for s in stages:
        if s.get("format"):
            continue
        rec = next((r for r in found if r["named"] and _round_of(r["named"])
                    and names_round(r["named"], s["label"])), None) or \
            next((r for r in found if not _round_of(r["named"]) and r["heading"]
                  and names_round(r["heading"], s["label"])), None)
        if rec:
            s["format"] = rec["text"]
            found.remove(rec)
    loose = [r for r in found if not _round_of(r["named"]) and not _round_of(r["heading"])
             and not any(names_round(r["heading"], s["label"]) for s in stages)]
    ahead = [s for s in stages if not s["done"] and s["step"] != "offer"]
    if len(ahead) != 1 or ahead[0].get("format") or not loose:
        return
    held = [s["date"] for s in stages if s["done"]]
    if not all(held):
        return                  # a round held on no day: the line may be its
    fits = [r for r in loose if not held or (r["day"] and r["day"] >= max(held))]
    if fits:
        ahead[0]["format"] = fits[-1]["text"]


def _from_format(stage) -> None:
    """Who the round is with, where and how long, from its Format line where its own line
    says none: "with Ana Rook and Kit Example, 14 Example Quay" was the only place the
    record named them, and the page showed nobody to meet (the maintainer's copy, 2026-12-09)."""
    parts = format_parts(stage.get("format"))
    if not str(stage.get("with") or "").strip() and parts["with"]:
        stage["with"] = parts["with"]
    if not str(stage.get("place") or "").strip() and parts["address"]:
        stage["place"] = parts["address"]
    if not stage.get("minutes") and parts["minutes"]:
        stage["minutes"] = parts["minutes"]


def _segments(text) -> list:
    """A Format line's parts, at each comma or semicolon outside brackets."""
    out, depth, cur = [], 0, ""
    for ch in str(text or ""):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(depth - 1, 0)
        if ch in ",;|\u00b7" and not depth:
            out.append(cur)
            cur = ""
            continue
        cur += ch
    out.append(cur)
    return [x.strip(" .") for x in out if x.strip(" .")]


_WITH_PART = re.compile(r"^(?:(?:meeting|interview(?:ing)?|panel)\s+)?with\s+(?P<who>.+)$|"
                        r"^(?:interviewers?|panel)\s*:\s*(?P<who2>.+)$", re.I)
_ENTRANCE_PART = re.compile(r"\b(?:entrance|door|reception|front desk|lobby|gate|ask for|"
                            r"sign in|check in)\b", re.I)
_FLOOR_PART = re.compile(r"\b(?:(?:ground|first|second|third|fourth|fifth|sixth|top|"
                         r"\d+(?:st|nd|rd|th)?)\s+floor|floor\s+[\w-]+|(?:level|unit|room|"
                         r"suite)\s+[\w-]+|meeting room)\b", re.I)
_STREET = (r"(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Square|Sq|Place|Pl|Way|Quay|Boulevard|"
           r"Blvd|Drive|Dr|Court|Ct|Terrace|Row|Crescent|Parade|Wharf|Plaza|Gardens|Hill|Walk|"
           r"Close|Yard|House|Tower|Building|Centre|Center|Campus|Exchange|Park)")
_ADDRESS_PART = re.compile(
    r"^\d+[A-Za-z]?(?:[-\u2013/]\d+[A-Za-z]?)?,?\s+(?!(?:min|mins|minutes?|hours?|hrs?|h|"
    r"people|persons?|interviewers?|questions?|rounds?|parts?|stages?|cases?|case studies)\b)"
    r"[^\W\d_]"
    r"|^(?-i:(?:[A-Z0-9][\w'.&-]*\s+)+" + _STREET + r")\.?(?:\s+\d+\w*)?$"
    r"|^[A-Z][^\W\d_]*(?:stra(?:ss|\u00df)e|gasse|weg|platz|laan|straat|gade|gatan|vej)\s+\d"
    r"|(?-i:\b[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}\b|\b[A-Z]{2}\s+\d{5}(?:-\d{4})?\b)", re.I)
# What a part says about the round itself, which ends a list of who it is with.
_KIND_PART = re.compile(r"\b(?:in[- ]person|on-?site|video|virtual|remote|zoom|teams|phone|"
                        r"behaviou?ral|case|interview\w*|presentation|coding|test|"
                        r"assessment|exercise|\d+\s*min\w*|hours?)\b", re.I)


def _minutes_in(text) -> int:
    t = str(text or "").lower()
    m = re.search(r"\b(\d{1,3})\s*[-\u2013]?\s*min", t)
    if m:
        return int(m.group(1))
    m = re.search(r"\b(\d)(?:\.(5))?\s*(?:hours?|hrs?)\b", t)
    if m:
        return int(m.group(1)) * 60 + (30 if m.group(2) else 0)
    if re.search(r"\bhalf an hour\b", t):
        return 30
    return 60 if re.search(r"\ban hour\b", t) else 0


def format_parts(text) -> dict:
    """A round's Format line in its parts, read as people write it: "in person, case study and
    behavioural, 60 min, with Ana Rook and Kit Example, 14 Example Quay, Leeds, North entrance,
    3rd floor, unit 5" is {kind: "in person, case study and behavioural, 60 min", with: "Ana
    Rook and Kit Example", address: "14 Example Quay, Leeds", entrance: "North entrance",
    floor: "3rd floor, unit 5", minutes: 60}. Each is "" (0) where the line does not say it."""
    kind, who, addr, door, floor = [], [], [], [], []
    minutes, mode = 0, ""
    for seg in _segments(text):
        at = re.match(r"^(?P<what>.*?)\s*\bat\s+(?P<where>\d.*)$", seg, re.I)
        if at and _ADDRESS_PART.search(at.group("where")):
            if at.group("what"):
                kind.append(at.group("what"))
            addr.append(at.group("where"))
            mode = "address"
            continue
        m = _WITH_PART.match(seg)
        if m:
            who.append(m.group("who") or m.group("who2"))
            mode = "with"
        elif _ENTRANCE_PART.search(seg):
            door.append(seg)
            mode = ""
        elif _FLOOR_PART.search(seg):
            floor.append(seg)
            mode = ""
        elif _ADDRESS_PART.search(seg):
            addr.append(seg)
            mode = "address"
        elif _KIND_PART.search(seg) or mode not in ("with", "address"):
            minutes = minutes or _minutes_in(seg)
            kind.append(seg)
            mode = ""
        elif mode == "with":
            who.append(seg)              # their title, or the next person
        else:
            addr.append(seg)             # the town, the postcode
    return {"kind": ", ".join(kind), "with": ", ".join(who), "address": ", ".join(addr),
            "entrance": ", ".join(door), "floor": ", ".join(floor), "minutes": minutes}


def away_zone(words, home=None) -> str:
    """The time zone a round's own words place it in ("in person at their Chicago office"),
    where that zone keeps another clock than the person's own; else "". `home` defaults to
    the person's zone."""
    import person
    if home is None:
        try:
            home = person.home_zone_named(person.directory()) or ""
        except person.NoProfile:
            home = ""
    words = " ".join(str(words or "").split())
    if not words or not home:
        return ""
    there = person.zone_in(words, home)
    if not there or there == home:
        return ""
    try:
        import zoneinfo
        now = dt.datetime.now(dt.timezone.utc)
        if now.astimezone(zoneinfo.ZoneInfo(there)).utcoffset() == \
                now.astimezone(zoneinfo.ZoneInfo(home)).utcoffset():
            return ""
    except Exception:  # noqa: BLE001  no zone data here: the names differ, so it may differ
        pass
    return there


def zone_unsure(stage, home=None, format_="") -> str:
    """For a round booked with a time and no zone whose own words (its name, its place, its
    format) name a city on another clock: that city's zone, which the time may well be in;
    else "". Read in the person's own zone it was five hours out (issue 369, item 11): a
    reader shows the day alone and asks, never guesses."""
    if not stage or not str(stage.get("time") or "").strip() or str(stage.get("zone") or "").strip():
        return ""
    return away_zone(" ".join(str(x or "") for x in (stage.get("label"), stage.get("place"),
                                                     stage.get("format"), format_)), home)


# The words a stage's name uses for a round of a hiring process (outcome_stages): a box with
# none of them is a note someone ticked.
_ROUND_WORD = re.compile(
    r"\b(?:interview\w*|screen\w*|round|stage|call|chat|conversation|meeting|meet|test\w*|"
    r"assess\w*|case|panel|final|offer\w*|present\w*|take[- ]?home|exercise|on-?site|"
    r"technical|coding|assignment|task|challenge|superday|loop|intro\w*|recruiter|hr|"
    r"talent|hiring manager|culture|fit|workshop|visit|debrief|discussion|session|"
    r"questionnaire|quiz|pairing|whiteboard|homework|reference\w*|"
    r"background check|portfolio|demo)\b", re.I)
# A box that opens on what happened or what to do is a note, whatever it names: "Paused until
# the hiring manager knew", "Waiting to hear from the recruiter".
_NOTE_START = re.compile(
    r"\s*(?:paused|on hold|hold|waiting|waited|wait|heard|sent|emailed|chased|followed up|"
    r"follow up|asked|told|need|needs|note|todo|to do|remember|withdr\w+|declined|rejected|"
    r"ghosted|pending|thank\w*)\b", re.I)
_ORDINAL_WORDS = ((r"first|initial|1st|one", "1"), (r"second|2nd|two", "2"),
                  (r"third|3rd|three", "3"), (r"fourth|4th|four", "4"))


def _round_of(label) -> str:
    """Which round a stage's name says ("round 2", "final"), or "": interview_pack._round_key,
    read here without the pack."""
    t = str(label or "").lower()
    for words, n in _ORDINAL_WORDS:
        t = re.sub(r"\b(?:%s)\b" % words, n, t)
    m = re.search(r"\b(?:round|stage)\s*(\d+)\b|\b(\d+)\s*(?:round|stage)\b", t)
    if m:
        return "round " + (m.group(1) or m.group(2))
    return "final" if re.search(r"\bfinal\b", t) else ""


def _one_line_a_round(stages: list) -> list:
    """Two lines for one round made one: a line written by hand under a booked round, with no
    day of its own ("Round 2: they said a case with a partner, about an hour, ..."), read as
    a second round still to come, with its whole note as its name (issue 369). The line with a
    day is the round; the other's words are kept as its `notes`."""
    out = []
    for s in stages:
        key = _round_of(s["label"])
        twin = next((o for o in out if key and _round_of(o["label"]) == key
                     and not (o["date"] and s["date"]) and o["done"] == s["done"]), None)
        if twin is None:
            out.append(s)
            continue
        keep, note = (s, twin) if s["date"] and not twin["date"] else (twin, s)
        keep = dict(keep, notes=list(twin.get("notes") or []) + [note["label"]])
        out[out.index(twin)] = keep
    return out


# outcome.md's own **Status:** word, as the tracker spells the same end (documents/README.md,
# /outcome Step 3): "interview_only" is the archive's word for a withdrawal.
_OUTCOME_STATUS = re.compile(r"^(?:\*\*)?Status:(?:\*\*)?[ \t]*([A-Za-z_ -]+?)\s*$", re.M | re.I)
_RESOLVED = {"hired": "hired", "rejected": "rejected", "no_response": "no_response",
             "no response": "no_response", "offer_declined": "offer_declined",
             "offer declined": "offer_declined", "interview_only": "withdrawn",
             "withdrawn": "withdrawn", "withdrew": "withdrawn"}


def outcome_status(text: str) -> str:
    """The end outcome.md's **Status:** line records, as the tracker spells it ("withdrawn"
    for the archive's "interview_only"), or "" for a process it says is still going or no
    line at all. Nothing read it, so a file saying "withdrawn" beside a tracker row still
    saying "interview" kept the interview live on the page (issue 369)."""
    m = _OUTCOME_STATUS.search(str(text or ""))
    return _RESOLVED.get(" ".join(m.group(1).lower().split()), "") if m else ""


def furthest(row: dict) -> str:
    """The furthest step an application reached, or "" for none."""
    status = str(row.get("status") or "").strip().lower()
    steps = [s["step"] for s in outcome_stages(outcome_md(row)) if s["done"]]
    if status in WIN - {"interview"}:
        steps.append("offer")
    if not steps and reached_interview(row):
        steps.append("screen")          # an interview with no stage written down
    return max(steps, key=STEPS.index) if steps else ""


# The questions an interview asked and the stories that answered them, across
# every application: /outcome adds a row per question, `tools/interview_pack.py
# asked` writes it, and the next pack reads it. A person's state file, kept
# beside the tracker's other records.
BANK = ("documents", "interview", "question_bank.csv")
# `source` is blank for a question the person was asked, and names where a question they
# were told about came from (the recruiter, a contact, a review site): a reported question
# is prepared for, never counted as asked.
BANK_COLUMNS = ("date", "company", "role", "stage", "question", "story", "landed", "note", "source")
LANDED = ("yes", "partly", "no")
MAX_BANK_LINES = 3


def bank(root: str | None = None) -> list[dict]:
    """Every row of the question bank, oldest first."""
    return _csv(os.path.join(root or person.state(), *BANK))


def brief_interviews(tracker, rows=None) -> str:
    """How far applications get, and what the question bank has learned."""
    import followups
    later = followups.superseded(tracker)
    sent = [r for r in tracker if id(r) not in later and not throttle.is_process(r)
            and str(r.get("status") or "").strip().lower() not in throttle.UNSENT | {""}]
    processes = [r for r in tracker if id(r) not in later and throttle.is_process(r)]
    rows = bank() if rows is None else rows
    lines = []
    if sent:
        reached = {s: 0 for s in STEPS}
        for r in sent:
            far = furthest(r)
            for s in STEPS[:STEPS.index(far) + 1] if far else ():
                reached[s] += 1
        lines.append("How far your applications get (outcome.md stages and the tracker):")
        if not reached["screen"]:
            lines.append("- Of %d sent, none has reached an interview yet." % len(sent))
        else:
            lines.append("- Of %d sent: %s." % (len(sent), ", ".join(
                "%s %s" % (STEP_WORDS[s], _rate(reached[s], len(sent)) if s == "screen"
                           else "%d" % reached[s]) for s in STEPS)))
        stops = [(reached[a] - reached[b], a) for a, b in zip(STEPS, STEPS[1:]) if reached[a]]
        if stops:
            lost, at = max(stops)
            if lost:
                lines.append("- Where they stop most: after %s (%d of %d went no further)."
                             % (STEP_WORDS[at], lost, reached[at]))
    if processes:
        lines.append("- Besides those, %d hiring process(es) with no application (a referral or "
                     "a recruiter's call), counted apart." % len(processes))
    asked: dict[str, list[dict]] = {}
    for r in rows:
        if _norm(r.get("question")) and not str(r.get("source") or "").strip():
            asked.setdefault(_norm(r.get("question")), []).append(r)
    again = sorted((v for v in asked.values() if len(v) > 1), key=lambda v: (-len(v), v[-1]["date"]))
    for v in again[:MAX_BANK_LINES]:
        last = v[-1]
        lines.append("- Asked %d times: \"%s\" (last at %s%s)." % (
            len(v), " ".join(str(last["question"]).split()), last.get("company") or "?",
            ", " + last["stage"] if last.get("stage") else ""))
    told: dict[str, list[str]] = {}
    for r in rows:
        story, landed = " ".join(str(r.get("story") or "").split()), str(r.get("landed") or "").strip().lower()
        if story and landed in LANDED:
            told.setdefault(story, []).append(landed)
    for verdict, word in (("yes", "landed"), ("no", "fell flat")):
        named = sorted(((sum(x == verdict for x in v), len(v), k) for k, v in told.items()
                        if any(x == verdict for x in v)), reverse=True)[:MAX_BANK_LINES]
        if named:
            lines.append("- Stories that %s: %s." % (word, "; ".join(
                "%s (%d of %d times told)" % (k, n, t) for n, t, k in named)))
    return "\n".join(lines)


# ------------------------------------------------------------------ the allocator's lift

@functools.lru_cache(maxsize=8)
def _bullet_wins(root: str) -> dict:
    tracker = _csv(os.path.join(root, "job_search_tracker.csv"))
    kept = drafts(root)
    wins: dict[str, int] = {}
    for c in application_cases(tracker):
        if not c["won"]:
            continue
        d = draft_for(c["row"], kept)
        for b in {b for j in (d or {}).get("jobs") or [] for b in j.get("bullets") or []}:
            wins[b] = wins.get(b, 0) + 1
    return wins


def bullet_wins() -> dict:
    """{bullet id: applications that reached an interview with it on the resume}."""
    return dict(_bullet_wins(person.state()))


# ------------------------------------------------------------------ rates, for a dashboard

# What a rate can be read by: the features `brief search` compares.
RATE_FEATURES = ("channel", "sector", "fit_band", "role_type")


def rates(tracker: list[dict], by: str = "channel", today=None) -> dict:
    """The interview rate of each group, with its n, for a dashboard to draw.

    {"by", "groups": [{"group", "reached", "decided", "rate", "enough"}], "waiting",
    "min_group"}. A count per channel ("12 portal, 3 referral") says nothing about which
    one works; a rate does, with the number it rests on beside it. Only decided
    applications count (application_cases): one inside SILENT_DAYS with no answer yet is
    `waiting`, never a miss. `enough` is False under MIN_GROUP: a rate to show with its
    n, and never one to compare. Biggest group first.
    """
    if by not in RATE_FEATURES:
        raise ValueError("rates are read by one of %s, not %r" % (", ".join(RATE_FEATURES), by))
    groups: dict[str, list[int]] = {}
    for c in application_cases(tracker, today):
        g = groups.setdefault(c.get(by) or "not recorded", [0, 0])
        g[0] += 1 if c["won"] else 0
        g[1] += 1
    rows = [{"group": k, "reached": h, "decided": n, "rate": round(h / n, 3),
             "enough": n >= MIN_GROUP} for k, (h, n) in groups.items()]
    rows.sort(key=lambda r: (-r["decided"], r["group"]))
    return {"by": by, "groups": rows, "waiting": _waiting(tracker, _today(today)),
            "min_group": MIN_GROUP}


# ------------------------------------------------------------------ CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("brief", help="what has worked, read before drafting")
    b.add_argument("area", choices=("messages", "documents", "search", "interviews"))
    b.add_argument("--route")
    b.add_argument("--channel")
    b.add_argument("--tier")
    e = sub.add_parser("event", help="the one-line audit when a result arrives")
    g = e.add_mutually_exclusive_group(required=True)
    g.add_argument("--contact", help="contact_id whose reply was just logged")
    g.add_argument("--company", help="employer whose application result was just recorded")
    e.add_argument("--role", default="", help="with --company: the role whose result it was")
    r = sub.add_parser("rates", help="the interview rate of each group with its n, as JSON, "
                                     "for /html-report")
    r.add_argument("--by", choices=RATE_FEATURES, default="channel")
    for p in (b, e, r):
        p.add_argument("--today")
    a = ap.parse_args(argv)
    import state
    tracker = _csv(person.state("job_search_tracker.csv"))
    if a.cmd == "rates":
        print(json.dumps(rates(tracker, a.by, a.today), indent=1))
        return 0
    if a.cmd == "brief" and a.area == "messages":
        out = brief_messages(state.load_contacts(), state.load_threads(), a.today,
                             a.route, a.channel, a.tier)
    elif a.cmd == "brief" and a.area == "documents":
        out = brief_documents(tracker, drafts(), a.today)
    elif a.cmd == "brief" and a.area == "interviews":
        out = brief_interviews(tracker)
    elif a.cmd == "brief":
        out = brief_search(tracker, a.today)
    elif a.contact:
        out = event_contact(state.load_contacts(), state.load_threads(), a.contact, a.today)
    else:
        out = event_company(tracker, drafts(), a.company, a.today, a.role)
    print(out or "(nothing on record yet: the defaults apply)")
    return 0


if __name__ == "__main__":
    import csv_store
    try:
        raise SystemExit(main())
    except csv_store.Conflicted as e:  # a merge left markers: say which file, read nothing
        print(f"what_works: {e}", file=sys.stderr)
        raise SystemExit(1) from None
