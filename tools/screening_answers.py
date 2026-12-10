#!/usr/bin/env python3
"""The eight to twelve form fields that actually gate a submission.

The system produces a resume, a cover letter and an outreach note, and then
leaves the candidate at a portal form asking whether they require
sponsorship, what their notice period is and what salary they expect. Those
answers decide whether the application is read at all, and until now nothing
wrote them down.

So they were retyped from memory, per application, which is how they drift. The
one most likely to be got wrong is the one that matters most: the sponsorship
question. Where the honest answer is a plain no, a candidate who hedges it
with an explanation nobody asked for has just told an ATS to filter them out.

The questions, answers and notes are the profile's (screening.py: they depend
on the person's country and situation). The facts in them are parsed here from
the profile's own documents: the notice period from the candidate profile, the
salary band from the table in the evaluation rubric, the sponsorship position
from the summary and the candidate profile. So a corrected fact propagates
instead of being corrected in one place and stale in the other twelve.

WHERE IT REFUSES. If a fact cannot be parsed out of the profile, this raises
rather than guessing or falling back to a default. An answer sheet that
silently carries a wrong sponsorship answer or a stale notice period is worse
than no answer sheet, because it will be trusted and pasted.

Usage:
    python3 tools/screening_answers.py --slug <application folder>
    python3 tools/screening_answers.py --print
"""

from __future__ import annotations

import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import person  # noqa: E402
import local_path  # noqa: E402


def _file(key: str, default: str) -> str:
    return person.file(key, default)


PROFILE = _file("candidate_profile", "01-candidate-profile.md")
EVALUATION = _file("evaluation", "04-job-evaluation.md")
CLAUDE_MD = _file("summary", "CLAUDE.md")
try:
    _SHEET = person.module("screening")
except person.NoProfile:
    # A profile with no screening.py still has its facts (the band, the notice, the
    # sponsorship position), which the interview pack and the consistency check read; only
    # the answer sheet itself needs the file, and says so when asked for.
    _SHEET = None


class MissingFact(RuntimeError):
    """A fact the answer sheet needs is not in the profile any more."""


def _read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as exc:
        raise MissingFact(f"cannot read {os.path.basename(path)}: {exc}") from exc


def notice_period() -> str:
    """The notice period, from the profile's own line.

    Parsed rather than hardcoded because a copy of a fact goes stale: a
    correction made in the profile must reach the answer sheet, and a stale
    earlier reading must not be reused. The line is a table row
    `**Notice period** | **one month**` or a sentence `**Notice: one month.**`,
    as the profile template writes it.
    """
    text = _read(PROFILE)
    m = re.search(r"\*\*Notice period\*\*\s*\|\s*\*\*([^*|]+)\*\*", text)
    if not m:
        m = re.search(r"\*\*Notice:\s*([^.*]+)\.?\*\*", text)
    if not m:
        raise MissingFact(f"no notice period in {os.path.basename(PROFILE)}")
    return m.group(1).strip().rstrip(".")


def salary_band() -> tuple[int, int, int]:
    """(walk-away floor, target low, target high) in the profile's currency,
    from the rubric's salary table."""
    text = _read(EVALUATION)
    floor = re.search(r"\*\*Walk-away floor\*\*\s*\|\s*\*\*([\d,]+)\*\*", text)
    target = re.search(r"\*\*Target\*\*\s*\|\s*\*\*([\d,]+)\s*-\s*([\d,]+)\*\*", text)
    if not (floor and target):
        raise MissingFact(f"no salary band table in {os.path.basename(EVALUATION)}")
    n = (lambda s: int(s.replace(",", "")))
    return n(floor.group(1)), n(target.group(1)), n(target.group(2))


# The mark between a label and its answer ("Sponsorship required: No", a table's "| No |"),
# never a space alone: "sponsorship no matter what" is no answer.
_SPONSOR_SEP = r"[ \t*_]*[:|?\-\u2013\u2014][ \t*_:|?\-\u2013\u2014]*"
# The ways a profile says no, read before any yes and taken out of the text before a yes is
# looked for: "No sponsorship is required.", "No visa sponsorship required." and
# "Sponsorship required: No" each held "sponsorship ... required", only the exact "no
# sponsorship required" was read as no, and the sheet answered Yes to the one question most
# likely to be filtered on (the maintainer's computer chat, 2026-12-09).
_SPONSOR_NO = re.compile(
    r"\bno (?:visa |work )?sponsorship (?:is |will be )?(?:required|needed)\b"
    r"|\b(?:visa |work )?sponsorship(?: (?:is |will be )?(?:required|needed))?" + _SPONSOR_SEP
    + r"(?:no|none|not (?:required|needed))\b"
    r"|\bsponsorship (?:is |will )?(?:not|no longer) (?:be )?(?:required|needed)\b"
    r"|\b(?:do|does|did|will|would|shall)\s+not\s+(?:\w+\s+){0,6}?(?:need|require)\s+"
    r"(?:visa\s+|work\s+)?sponsorship\b"
    r"|\b(?:don['\u2019]?t|doesn['\u2019]?t|won['\u2019]?t|never)\s+(?:\w+\s+){0,6}?"
    r"(?:need|require)\s+(?:visa\s+|work\s+)?sponsorship\b"
    r"|\b(?:need|needs|require|requires) no (?:visa |work )?sponsorship\b", re.I)
# A yes written as an answer ("Sponsorship required: Yes"), then a yes said as a statement.
_SPONSOR_YES_ANSWER = re.compile(
    r"\b(?:visa |work )?sponsorship(?: (?:is |will be )?(?:required|needed))?" + _SPONSOR_SEP
    + r"yes\b", re.I)
_SPONSOR_YES = re.compile(
    r"\bsponsorship (?:is |will be )?(?:required|needed)\b"
    r"|\b(?:need|needs|require|requires|will need)\s+(?:visa\s+|work\s+)?sponsorship\b", re.I)
# A question as a form asks it, or words in quotes, is nobody's position: "Is sponsorship
# required?" beside "No sponsorship required." is one no.
_ASKED = re.compile(r"[^.!?\n]*\?|\"[^\"\n]{0,300}\"|\u201c[^\u201d\n]{0,300}\u201d")


def sponsorship_said(text: str) -> tuple[bool, bool]:
    """(says no, says yes): whether `text` states that sponsorship is not required, and
    whether, once every way of saying no is taken out, it states that it is."""
    no = bool(_SPONSOR_NO.search(text or ""))
    rest = _SPONSOR_NO.sub(" ", text or "")
    yes = bool(_SPONSOR_YES_ANSWER.search(rest)) or bool(_SPONSOR_YES.search(_ASKED.sub(" ", rest)))
    return no, yes


def requires_sponsorship() -> bool:
    """What the profile says, in so many words, and never a default.

    Checked rather than assumed. If the sponsorship position ever changes, this
    answer must change the same day the profile changes, not whenever somebody
    remembers this file exists. The profile says no ("No sponsorship is required",
    "Sponsorship required: No", "does not require sponsorship") or yes ("sponsorship
    required"); a no stands over a yes said in passing, and saying neither, or both as
    answers, raises rather than guess.
    """
    text = _read(CLAUDE_MD) + "\n" + _read(PROFILE)
    no, yes = sponsorship_said(text)
    # A no stands over a yes said in passing ("skips roles that require sponsorship"), as it
    # did before: refused for that, a profile that says no plainly got no answer at all (the
    # maintainer's copy, rehearsed 2026-12-10). Only a yes written as an answer
    # ("Sponsorship required: Yes") beside a no is two answers, and is never guessed.
    if no and _SPONSOR_YES_ANSWER.search(_SPONSOR_NO.sub(" ", text)):
        raise MissingFact(
            "The profile says both that sponsorship is required and that it is not. This "
            "answer is the one most likely to be filtered on, so it is not guessed: say it "
            "one way in the profile.")
    if no:
        return False
    if yes:
        return True
    raise MissingFact(
        "The profile no longer states whether sponsorship is required. This "
        "answer is the one most likely to be filtered on, so it is not "
        "guessed.")


def answers(posted=None) -> list[tuple[str, str, str]]:
    """(question as portals ask it, the answer, the note for the candidate). `posted` is the
    posting's own range for where the person is, (low, high), which moves the pay answer
    (`moved_band`)."""
    return [(q, a, n) for q, a, n, _d in _answers(posted)]


def _answers(posted=None) -> list[tuple[str, str, str, bool]]:
    if _SHEET is None:
        raise MissingFact("the profile has no screening.py, the form's questions: /setup "
                          "writes it")
    floor, low, high = salary_band()
    facts = dict(floor=floor, low=low, high=high, notice=notice_period(),
                 sponsor_answer="Yes" if requires_sponsorship() else "No")
    lo2, hi2, why, decide = moved_band(low, high, *(posted or (None, None)))
    out = []
    for q, a, n in _SHEET.QUESTIONS:
        if re.search(r"\{(?:low|high)\b", a):
            here = dict(facts, low=lo2, high=hi2)
            out.append((q, a.format(**here), (n.format(**here) + " " + why).strip(), decide))
        else:
            out.append((q, a.format(**facts), n.format(**facts), False))
    return out


def moved_band(low: int, high: int, plo=None, phi=None) -> tuple[int, int, str, bool]:
    """(low, high, why, decide): the person's band, moved to the posting's own range. The
    same band went on every form, below the employer's own minimum on eight postings and
    above the whole range on three (2026-11-03), though its note said to let the posted
    range move it. Above the band, the answer starts at their minimum; overlapping, it keeps
    to the part both share; below the band, or barely meeting it, it is the person's to
    decide, and says so."""
    if not (plo and phi) or phi < plo:
        return low, high, "", False
    said = f"The posting pays {plo:,} to {phi:,}"
    if phi < low:
        return low, high, (f"{said}, all of it below your band of {low:,} to {high:,}: decide "
                           "before you answer whether to apply at their pay."), True
    if plo > high:
        top = max(plo, round((plo + phi) / 2 / 1000) * 1000)
        return plo, top, (f"{said}, above your band of {low:,} to {high:,}: this answer starts "
                          "at their minimum, so it never asks for less than they offer."), False
    lo2, hi2 = max(low, plo), min(high, phi)
    if (lo2, hi2) == (low, high):
        return low, high, "", False
    if hi2 - lo2 < 5000:
        return lo2, max(hi2, lo2), (f"{said}, which barely meets your band of {low:,} to "
                                    f"{high:,}: decide what to answer."), True
    return lo2, hi2, f"{said}: this answer keeps to the part of your band inside it.", False


def posted_range(posting: str) -> tuple | None:
    """(low, high) the posting states for where the person is, or None."""
    if not str(posting or "").strip():
        return None
    try:
        import posting_profile
        p = posting_profile.pay(posting)
    except Exception:  # noqa: BLE001  a posting that cannot be read moves nothing
        return None
    if p.get("where") != "home" or not (p.get("low") and p.get("high")):
        return None
    return int(p["low"]), int(p["high"])


NEEDS_A_PERSON = tuple(getattr(_SHEET, "NEEDS_A_PERSON", ()))


def render(company: str = "", role: str = "", posting: str = "") -> str:
    head = f"# Screening answers: {role or '<role>'} at {company or '<company>'}\n"
    lines = [head,
             "Generated from `01-candidate-profile.md`, `CLAUDE.md` and the salary",
             "table in `04-job-evaluation.md`. Correct a fact there, not here.\n"]
    for question, answer, note, decide in _answers(posted_range(posting)):
        flag = ("  **(decide per application)**" if question in NEEDS_A_PERSON or decide
                else "")
        lines.append(f"### {question}{flag}\n")
        lines.append(f"**{answer}**\n")
        lines.append(f"{note}\n")
    lines.append("---\n")
    lines.append("Answers given on a portal are recorded in `form_fields.txt` in this")
    lines.append("folder, so a follow-up or a second application does not contradict")
    lines.append("the first.")
    return "\n".join(lines) + "\n"


# One answer as the file holds it: its heading, then everything up to the next one or the
# closing note.
_BLOCK = re.compile(r"^###[ \t]+(.+?)[ \t]*\n(?:(?!^###[ \t]|^---[ \t]*$).*\n?)*", re.M)
_FLAG = re.compile(r"\s*\*\*\(decide per application\)\*\*$")


def _keep_added(body: str, old: str) -> str:
    """`body`, the sheet as written now, with every answer the folder's earlier sheet held
    that this one does not write: the form's own questions tools/form_answers.py added ("Why
    us?"), kept before the closing note. The sheet was written whole, and a redraft reran it
    (tools/record_drafts.py), so every answer added to the form was lost (the maintainer's
    computer chat, 2026-12-09). An answer only this file writes, flagged to decide per
    application, is never kept from the old sheet."""
    written = {_FLAG.sub("", m.group(1)).strip() for m in _BLOCK.finditer(body)}
    added = []
    for m in _BLOCK.finditer(old or ""):
        if _FLAG.search(m.group(1)):
            continue
        q = m.group(1).strip()
        if q and q not in written:
            written.add(q)
            added.append(m.group(0).rstrip("\n") + "\n\n")
    if not added:
        return body
    foot = re.search(r"^---[ \t]*$", body, re.M)
    at = foot.start() if foot else len(body)
    return body[:at] + "".join(added) + body[at:]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--slug", help="application folder under documents/applications/")
    ap.add_argument("--company", default="")
    ap.add_argument("--role", default="")
    ap.add_argument("--print", dest="show", action="store_true")
    a = ap.parse_args(argv)

    posting = ""
    if a.slug:
        # The posting outreach.py archived beside it: its own range moves the pay answer.
        try:
            with open(person.state("documents", "applications", a.slug, "job_posting.md"),
                      encoding="utf-8") as fh:
                posting = fh.read()
        except OSError:
            posting = ""
    try:
        body = render(a.company, a.role, posting)
    except MissingFact as exc:
        print(f"screening_answers: {exc}", file=sys.stderr)
        return 2

    if a.show or not a.slug:
        print(body)
        return 0

    folder = person.state("documents", "applications", a.slug)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "screening_answers.md")
    try:
        with open(path, encoding="utf-8") as fh:
            body = _keep_added(body, fh.read())
    except OSError:
        pass                    # the first sheet in this folder: nothing added to keep
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    print(f"screening_answers: wrote {local_path.rel(path, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
