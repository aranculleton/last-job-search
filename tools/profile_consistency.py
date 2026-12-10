#!/usr/bin/env python3
"""The facts a screen checks first, said the same way everywhere in the profile.

The pay band, the walk-away floor, the notice period and the sponsorship position each
have one source, and tools/screening_answers.py reads them from it: the salary table in
04-job-evaluation.md, the notice line in 01-candidate-profile.md, the sponsorship sentence
in CLAUDE.md and 01-candidate-profile.md. A person had one target band in the candidate
profile's logistics and another in the rubric, and an interview pack could have quoted
either to a recruiter who already had the other from the form.

This reads every other place in profile/ that restates one of them, and names each that
says something different. It never decides which is right: the source wins by default,
and the person says when the source is the one that is stale.

    python3 tools/profile_consistency.py          # exit 1 when anything disagrees
    python3 tools/profile_consistency.py --json
    python3 tools/profile_consistency.py --reviewed profile/<file>:<line>
                                                  # the person read it: both are right

A finding the person has read and says is right as it stands is kept in
profile/consistency_reviewed.json with the sentence it was about, and is not raised again
until that sentence changes.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import person  # noqa: E402
import local_path  # noqa: E402

# A money amount: 110,000 or 110000 or 110k, with or without a currency in front.
_CUR = r"(?:[A-Z]{2,3}\s?\$?|[$£€]|[A-Z]{1,2}\$)?\s?"
_AMOUNT = r"(\d{2,3}(?:,\d{3})|\d{5,6}|\d{2,3}\s?[kK])\b"
_RANGE = re.compile(_CUR + _AMOUNT + r"\s*(?:to|-|–|and)\s*" + _CUR + _AMOUNT
                    # "110 to 130k": the k on the second amount is the first's too
                    + r"|" + _CUR + r"(\d{2,3})\s*(?:to|-|–)\s*" + _CUR + r"(\d{2,3})\s?[kK]\b")
_SINGLE = re.compile(_CUR + _AMOUNT)
# A line about what the person wants, as against what they earn now or what a market pays.
_TARGET = re.compile(r"\b(?:target\w*|expect\w*|asking|band|looking for|salary|compensation|"
                     r"aim\w*)\b", re.I)
_NOT_TARGET = re.compile(r"\b(?:current(?:ly)?|base of|earn\w*|market|benchmark|levels\.fyi|"
                         r"glassdoor|posted|posting|range for|median|percentile|offer(?:ed)?|"
                         r"previous|was paid|norms?|guide|survey|typical|average|reported|"
                         r"their band|our band|band is|"
                         # a posting's stated range against the person's knockout line: "a
                         # range topping out between 100,000 and 104,999 is ranked down"
                         r"topping out|tops out|ranked down|knock-?outs?|cut line|is cut|not cut|"
                         r"stated range|whole range|"
                         # "a range whose maximum is below 100,000 is a cut": a posting's top,
                         # held against a line set on purpose below the walk-away floor
                         r"maximum|is a cut|a hard cut|range whose|whose range|"
                         r"top of (?:the|its|a) range)\b", re.I)
# The person's screening rules for postings (profile/10-triage-blockers.md): every amount in
# them is a line a posting's range is held against, never the person's own band or floor.
RULE_FILES = ("10-triage-blockers.md",)
_FLOOR = re.compile(r"\b(?:floor|walk[- ]away|minimum|bottom line)\b", re.I)
_NOTICE = re.compile(r"\bnotice(?: period)?\b(?:\s*(?:is|of|:|\|))?", re.I)
_DURATION = re.compile(r"\b(\d+|one|two|three|four|six|eight|twelve)\s+(week|month)s?\b", re.I)
_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "six": 6, "eight": 8, "twelve": 12}
_NEEDS = re.compile(r"\b(?:need|needs|require|requires|requiring|will need)\s+(?:visa\s+|work\s+)?"
                    r"sponsorship\b|\bsponsorship (?:is |will be )?(?:required|needed)\b", re.I)
_NO_SPONSOR = re.compile(r"\bno (?:visa )?sponsorship\b|\b(?:not|never|don'?t|doesn'?t|won'?t)\s+"
                         r"(?:\w+\s+){0,2}(?:need|require)\w*\s+(?:visa\s+)?sponsorship\b"
                         r"|\bneed no sponsorship\b|\bwithout sponsorship\b", re.I)


def _range_of(m) -> tuple:
    """(low, high) from a _RANGE match, whichever of its two shapes matched."""
    if m.group(1):
        return _amount(m.group(1)), _amount(m.group(2))
    return int(m.group(3)) * 1000, int(m.group(4)) * 1000


def _amount(text: str) -> int:
    t = text.replace(",", "").replace(" ", "")
    return int(t[:-1]) * 1000 if t[-1:] in "kK" else int(t)


def _months(text: str) -> float | None:
    m = _DURATION.search(text)
    if not m:
        return None
    n = int(m.group(1)) if m.group(1).isdigit() else _WORDS[m.group(1).lower()]
    return n if m.group(2).lower() == "month" else round(n / 4.345, 2)


def _files() -> list[str]:
    """Every markdown file in the profile, and the data file that carries the person's
    networking wording."""
    found = sorted(glob.glob(os.path.join(glob.escape(person.path()), "*.md")))
    nets = person.path("networking.py")
    return found + ([nets] if os.path.exists(nets) else [])


def _rel(path: str) -> str:
    return "profile/" + local_path.rel(path, person.path()).replace(os.sep, "/")


_QUOTED = re.compile(r"\"[^\"]{0,300}\"|\u201c[^\u201d]{0,300}\u201d")


def _sentence_spans(text: str) -> list[tuple[int, str]]:
    """(offset, sentence) for every sentence, a sentence never running past a blank line, a
    list item or a table row: the unit a fact is stated in."""
    out = []
    for block in re.finditer(r"[^\n]+(?:\n(?![ \t]*(?:[-*+|#>]|\d+[.)]|\n))[^\n]+)*", text):
        for m in re.finditer(r"[^.!?;]+(?:[.!?;]+|$)", block.group(0)):
            if m.group(0).strip():
                out.append((block.start() + m.start(), m.group(0)))
    return out


# The person's rule for a temporary status: "name the permit only when asked directly". A
# stock answer that says to volunteer the expiry contradicts it, and the app's own template
# once seeded exactly that sentence.
_ASKED_ONLY = re.compile(r"\b(?:permit|visa|expiry|status)\b[^.\n]{0,160}\b(?:only (?:when|if) "
                         r"(?:asked|prompted)|when asked directly|unless asked)\b", re.I)
_VOLUNTEER = re.compile(r"\b(?:state|mention|give|volunteer|say)\s+(?:the\s+)?(?:expiry|"
                        r"date|end date)(?:\s+date)?\s+plainly\b|\bvolunteer (?:the )?(?:expiry|"
                        r"permit|visa)\b", re.I)
# How to answer once asked is the rule kept, not broken: "asked directly how long it runs,
# state the expiry plainly" was flagged as volunteering it.
_WHEN_ASKED = re.compile(r"\b(?:when|if|once|only if|unless|where)\s+(?:\w+\s+){0,2}asked\b|"
                         r"\basked (?:directly|outright|about it|how long)\b", re.I)

# What the person has read and says is right as it stands: {file, fact, said, sentence}.
REVIEWED_FILE = "consistency_reviewed.json"


def _key(f: dict) -> tuple:
    return (f["file"], f["fact"], f["said"], " ".join(str(f.get("sentence", "")).split()))


def reviewed() -> list[dict]:
    """The findings the person has reviewed and kept, from profile/consistency_reviewed.json."""
    path = person.path(REVIEWED_FILE)
    try:
        with open(path, encoding="utf-8") as fh:
            rows = json.load(fh).get("reviewed") or []
    except (OSError, ValueError, AttributeError):
        return []
    return [r for r in rows if isinstance(r, dict)]


def _sentence_at(text: str, offset: int) -> str:
    """The sentence of `text` holding `offset`, as _sentence_spans cuts it."""
    for start, sent in _sentence_spans(text):
        if start <= offset < start + len(sent):
            return sent
    return ""


def findings(unread: list | None = None, kept: list | None = None) -> list[dict]:
    """[{file, line, fact, said, source, sentence}] for every restatement that disagrees
    with its source and that the person has not reviewed and kept (those go in `kept`, when
    given). A fact whose source cannot be read is not checked, and is named in `unread`
    (when given) rather than passed silently."""
    found = _all_findings(unread)
    done = {_key(r) for r in reviewed()}
    if kept is not None:
        kept.extend(f for f in found if _key(f) in done)
    return [f for f in found if _key(f) not in done]


# A line saying a second figure is meant: it holds with one employer only, it is what a
# contract says and not what employers hear, or it was superseded. A contract's three months,
# beside the line saying only the current employer holds them to it and everyone else hears
# one month, became a To do card calling it a contradiction (a helper chat, 2026-11-10, H-7).
_SCOPED = re.compile(r"\b(?:applies|apply|holds?|counts?) only\b|\bonly (?:with|for|applies|"
                     r"holds|to|at|when|if)\b|\bexcept (?:with|for|at|where)\b|\bsuperseded\b|"
                     r"\bon purpose\b|\bdeliberate(?:ly)?\b|\b(?:every|any|all) other "
                     r"employers?\b|\b(?:employers?|recruiters?|everyone else) (?:hears?|are "
                     r"told|is told|get told)\b", re.I)
_ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s")
_ABOUT_NOTICE = re.compile(r"\b(?:notice|contract\w*)\b", re.I)


def _explained(text: str, start: int, length: int) -> bool:
    """Does the sentence at `start`, or the list item it is part of (its first line and the
    lines continuing it, never a heading or a neighbouring item), say its figure is meant to
    differ (_SCOPED), about the notice or the contract? Any scoping word within two lines, a
    heading included, hid a real second notice (the review of H-7, 2026-11-11)."""
    if _SCOPED.search(text[start:start + length]):
        return True
    lines = text.splitlines()
    i = text.count("\n", 0, start)
    if i >= len(lines):
        return False
    first = i
    while first >= 0 and lines[first].strip() and not _ITEM.match(lines[first]) \
            and lines[first][:1].isspace():
        first -= 1
    if first < 0 or not _ITEM.match(lines[first]):
        return False                     # not in a list item: the sentence alone explains it
    end = first + 1
    while end < len(lines) and lines[end].strip() and not _ITEM.match(lines[end]) \
            and lines[end][:1].isspace():
        end += 1
    item = "\n".join(lines[first:end])
    return bool(_SCOPED.search(item)) and bool(_ABOUT_NOTICE.search(item))


# A sentence ranking a file as where the person's facts come from, and the file it names.
# Only wording that makes a file the source of the person's facts: a bare "overrides" or
# "takes precedence" is about rules or postings, and named three lines that ranked nothing
# (the review of PD-4, 2026-11-11).
_RANKS = re.compile(r"\b(?:(?:primary|main|first|only) )?source (?:of|for) (?:\w+ ){0,2}"
                    r"facts?\b|\bsource of truth\b|\bfacts? (?:\w+ ){0,2}come from\b", re.I)
# A line saying a file is not, or never, that source.
_NEGATED = re.compile(r"\b(?:never|not|no longer|isn'?t|aren'?t|nor)\b", re.I)
_A_FILE = re.compile(r"[\w./-]+\.(?:pdf|docx?|txt|md|tex|py|json)\b", re.I)
# Where a sentence ends inside a line: a full stop, a space and a capital. A file's own dot
# has no space after it, so "employers.py's" stays whole.
_SENTENCE_END = re.compile(r"\.\s+(?=[A-Z])")


def _outside_sources(texts: dict) -> list[dict]:
    """Each sentence in the profile that makes a file outside person.json `grounding.sources`
    the source of the person's facts, or ranks it above them: one person's candidate profile
    called an old hand-made resume the "primary source for facts" and ranked it first, while
    the rule is that the profile wins and an older resume is never a source (the audit's PD-4,
    2026-11-10)."""
    try:
        sources = {os.path.basename(str(x)) for x in
                   person.get("grounding.sources", ["01-candidate-profile.md", "CLAUDE.md",
                                                    "bullets.py"])}
    except person.NoProfile:
        return []
    out = []
    for path, text in texts.items():
        # By line: a file's name carries dots, which end a sentence for _sentence_spans.
        for i, line in enumerate(text.splitlines(), 1):
            if not _RANKS.search(line):
                continue
            # Only the sentence that ranks: "name collisions are employers.py's ... Source of
            # truth for every claim: 01-candidate-profile.md." named employers.py as a
            # source of facts (the maintainer's copy, 2026-12-02).
            said = " ".join(s for s in _SENTENCE_END.split(line)
                            if _RANKS.search(s) and not _NEGATED.search(s))
            for m in _A_FILE.finditer(said):
                name = m.group(0).strip("./")
                if os.path.basename(name) in sources:
                    continue
                out.append({"file": _rel(path), "line": i,
                            "fact": "where facts come from", "said": name,
                            "source": "the files person.json grounding.sources names (%s), "
                                      "the profile first" % ", ".join(sorted(sources)),
                            "sentence": " ".join(line.split())})
    return out


def _all_findings(unread: list | None = None) -> list[dict]:
    import screening_answers as sheet     # reads the profile as it loads
    out: list[dict] = []
    try:
        floor, low, high = sheet.salary_band()
    except sheet.MissingFact as exc:
        if unread is not None:
            unread.append("pay band: %s" % exc)
        floor = low = high = None
    try:
        notice = sheet.notice_period()
    except sheet.MissingFact as exc:
        if unread is not None:
            unread.append("notice period: %s" % exc)
        notice = ""
    try:
        sponsor = sheet.requires_sponsorship()
    except sheet.MissingFact as exc:
        # Said both ways, the answer sheet refuses to guess; here the candidate profile, the
        # source of truth, gives the position and the other way of saying it is named.
        try:
            with open(sheet.PROFILE, encoding="utf-8") as fh:
                no, yes = sheet.sponsorship_said(fh.read())
        except OSError:
            no = yes = False
        sponsor = yes if no != yes else None
        if sponsor is None and unread is not None:
            unread.append("sponsorship: %s" % exc)
    notice_m = _months(notice) if notice else None
    # The file that says it, of the two requires_sponsorship() reads.
    sponsor_src = next((_rel(f) for f in (sheet.CLAUDE_MD, sheet.PROFILE)
                        if os.path.exists(f) and sheet.sponsorship_said(
                            open(f, encoding="utf-8").read())[0 if sponsor is False else 1]),
                       _rel(sheet.CLAUDE_MD))
    texts = {}
    for path in _files():
        try:
            with open(path, encoding="utf-8") as fh:
                texts[path] = fh.read()
        except OSError:
            continue
    rule = next(((p_, m.group(0)) for p_, t in texts.items() for m in [_ASKED_ONLY.search(t)]
                 if m), None)
    if rule:
        for p_, t in texts.items():
            for m in _VOLUNTEER.finditer(t):
                before = t[max(0, t.rfind("\n", 0, m.start()) + 1):m.start()]
                if re.search(r"\b(?:never|don'?t|do not|not|avoid)\b[^.]*$", before, re.I):
                    continue        # "Never volunteer the expiry" is the rule itself
                sent = _sentence_at(t, m.start())
                if _WHEN_ASKED.search(sent):
                    continue        # how to answer once asked is the rule kept
                out.append({"file": _rel(p_), "line": t.count("\n", 0, m.start()) + 1,
                            "fact": "permit disclosure", "said": m.group(0),
                            "source": "\"%s\" in %s" % (" ".join(rule[1].split())[:90],
                                                         _rel(rule[0])),
                            "sentence": " ".join(sent.split())})
    out += _outside_sources(texts)
    evaluation = os.path.normpath(sheet.EVALUATION)
    for path, text in texts.items():
        # Quoted text is a question a form asks or words someone else said ("will you
        # require sponsorship?"), never the person's position: blanked, offsets kept.
        masked = _QUOTED.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
        source_rows = os.path.normpath(path) == evaluation
        rules = os.path.basename(path) in RULE_FILES
        for start, sent in _sentence_spans(masked):
            i = text.count("\n", 0, start) + 1
            whole = " ".join(text[start:start + len(sent)].split())
            line = text.splitlines()[i - 1].strip() if text.splitlines() else ""
            if source_rows and re.match(r"^\|\s*\*\*(?:Target|Walk-away floor)\*\*", line):
                continue
            if sent.rstrip(" *_\"'\u201d").endswith("?"):
                continue        # a question as a form asks it, not a statement of fact
            if low is not None and not rules and _TARGET.search(sent) \
                    and not _NOT_TARGET.search(sent):
                for m in _RANGE.finditer(sent):
                    a, b = _range_of(m)
                    if a >= 1000 and (a, b) != (low, high):
                        out.append({"file": _rel(path), "line": i, "fact": "pay band",
                                    "said": m.group(0).strip(),
                                    "source": "%s to %s in %s" % (
                                        "{:,}".format(low), "{:,}".format(high),
                                        _rel(sheet.EVALUATION)),
                                    "sentence": whole})
            if floor is not None and not rules and _FLOOR.search(sent) \
                    and not _RANGE.search(sent) and not _NOT_TARGET.search(sent):
                for m in _SINGLE.finditer(sent):
                    v = _amount(m.group(1))
                    if v >= 1000 and v != floor:
                        out.append({"file": _rel(path), "line": i, "fact": "walk-away floor",
                                    "said": m.group(0).strip(),
                                    "source": "%s in %s" % ("{:,}".format(floor),
                                                            _rel(sheet.EVALUATION)),
                                    "sentence": whole})
            if notice_m is not None and _NOTICE.search(sent):
                after = sent[_NOTICE.search(sent).start():]
                said = _months(after)
                if said is not None and abs(said - notice_m) > 0.01 \
                        and not _explained(text, start, len(sent)):
                    out.append({"file": _rel(path), "line": i, "fact": "notice period",
                                "said": _DURATION.search(after).group(0),
                                "source": "%s in %s" % (notice, _rel(sheet.PROFILE)),
                                "sentence": whole})
            if sponsor is not None:
                own = masked[start:start + len(sent)]
                if own.rstrip(" *_\"'").endswith("?"):
                    continue
                # Every way of saying no the answer sheet reads ("Sponsorship required: No")
                # is a no here too, never a "sponsorship required".
                need = _NEEDS.search(_NO_SPONSOR.sub("", sheet._SPONSOR_NO.sub(" ", own)))
                said_no = _NO_SPONSOR.search(own) or sheet._SPONSOR_NO.search(own)
                if sponsor is False and need:
                    out.append({"file": _rel(path), "line": i, "fact": "sponsorship",
                                "said": need.group(0),
                                "source": "no sponsorship required, in %s" % sponsor_src,
                                "sentence": whole})
                elif sponsor is True and said_no:
                    out.append({"file": _rel(path), "line": i, "fact": "sponsorship",
                                "said": said_no.group(0),
                                "source": "sponsorship required, in %s" % sponsor_src,
                                "sentence": whole})
    return out


def report(found: list[dict], unread: list | None = None, kept: list | None = None) -> str:
    skipped = ["Not checked, %s" % u for u in unread or ()]
    if kept:
        skipped.append("%d place(s) you reviewed and kept as they are (%s); a change to one "
                       "of those sentences checks it again." % (len(kept), REVIEWED_FILE))
    if not found:
        return "\n".join(["The pay band, floor, notice period, sponsorship and permit disclosure "
                          "are said the same way everywhere%s." % (
                              " that could be read" if unread else "")] + skipped)
    lines = ["%d place(s) in the profile say a fact differently from its source:" % len(found)]
    for f in found:
        where = "%s:%d" % (f["file"], f["line"]) if f["line"] else f["file"]
        lines.append("- %s, %s: %s" % (where, f["fact"], "says \"%s\"; the source says %s"
                                       % (f["said"], f["source"]) if f["said"] else f["source"]))
    lines.append("Change each to the source, or, if the source is the stale one, correct the "
                 "source: the form answers, the interview packs and the letters all read it. "
                 "Where both are right on purpose (a line set for postings, say), keep it: "
                 "python3 tools/profile_consistency.py --reviewed <file>:<line>")
    return "\n".join(lines + skipped)


def keep(where: list[str], today: str = "") -> list[str]:
    """Record each finding at `where` (profile/<file>:<line>) as reviewed and kept by the
    person. Returns what it recorded, one line each; a place with no finding is said so."""
    import datetime as dt
    found = findings()
    rows, said = reviewed(), []
    for w in where:
        hit = [f for f in found if "%s:%d" % (f["file"], f["line"]) == w.strip()]
        if not hit:
            said.append("%s: nothing is raised there now, so nothing was recorded." % w)
            continue
        for f in hit:
            rows.append({"file": f["file"], "fact": f["fact"], "said": f["said"],
                         "sentence": f.get("sentence", ""),
                         "date": today or dt.date.today().isoformat()})
            said.append("%s: %s \"%s\" kept as it is." % (w, f["fact"], f["said"]))
    if len(rows) != len(reviewed()):
        with open(person.path(REVIEWED_FILE), "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"reviewed": rows}, fh, indent=1)
            fh.write("\n")
    return said


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--reviewed", nargs="+", metavar="FILE:LINE",
                    help="the person read the finding there and says it is right as it stands")
    a = ap.parse_args(argv)
    unread: list = []
    kept: list = []
    try:
        if a.reviewed:
            print("\n".join(keep(a.reviewed)))
            return 0
        found = findings(unread, kept)
    except person.NoProfile:
        print("profile_consistency: no profile/ yet: /setup builds one.")
        return 0
    print(json.dumps(found, indent=1) if a.json else report(found, unread, kept))
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
