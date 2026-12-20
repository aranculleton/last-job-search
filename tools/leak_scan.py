#!/usr/bin/env python3
"""Fail if a tree holds anything that identifies a person: the app's last gate.

The app is public and its history is permanent, so nothing may reach it that
names its maintainer, his contacts, his employers or his applications. This
scan runs on the exact tree about to be pushed, before every push (branches
too, because a public repo's branches are public), and again in the app's CI.

It checks two kinds of thing.

  Structure (needs no list, catches anyone's data):
    - a personal path (tools/personal_paths.py) present in the tree
    - an email address outside the reserved example domains
    - a phone number outside the ranges reserved for fiction
    - a LinkedIn profile URL with a real-looking handle
    - a binary file that is not a vendored font or an allowlisted example

  Denylist (the specific people and organizations):
    - one token per line, from --tokens FILE and/or the LJS_LEAK_TOKENS
      environment variable (how CI receives it, as an encrypted Actions
      secret). The list itself is personal data: it never lives in the app.
      A plain line matches case-insensitively on word boundaries; a line
      starting "=" matches case-sensitively ("=AB" must not hit "ab").
      Lines starting "#" are comments. An entry with accents matches without
      them too: "Zoë" in the list finds "zoe-quillfeather" in a filename.

Findings name the file, the line and WHICH denylist entry matched (by number),
never the token itself: CI logs of a public repo are public, and printing the
token would publish exactly what the scan exists to keep out.

Allowances (--allow FILE, or the app's own ALLOW below): "path-glob<TAB>regex".
Text matching the regex on a line of a matching path is blanked before the
token scan. The LICENSE copyright line is the one allowance the maintainer's
name gets. In the market tables (tools/markets/) a job board's or a pay source's name,
and its own address, are set aside where the name is the address's (market_allowance).

Usage:
    python3 tools/leak_scan.py <tree> [--tokens FILE] [--allow FILE] [--show]
    python3 tools/leak_scan.py --text <file>... [--tokens FILE]   # a PR description,
                                                                  # commit messages
    --show prints the matched token (local use only, never in CI).
Exit 0 clean, 1 findings, 2 usage.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from personal_paths import _regex, is_personal  # noqa: E402

# Reserved for documentation by RFC 2606 / 6761, plus the noreply addresses
# that appear in commit trailers and bot configuration.
SAFE_EMAIL_DOMAINS = (
    "example.com", "example.org", "example.net", "example.co.uk", "example.ca",
    "users.noreply.github.com", "noreply.github.com", "anthropic.com",
)
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)\b")

# An international number: "+" then 10 to 15 digits, spaces, dots or hyphens. And a
# number written the way its own country writes it, with no "+": a UK mobile written from
# its 0 and a US number with its area code in brackets both passed the scan that guards
# public issues, pull requests and commits (the maintainer's computer chat, 2026-12-09).
# Only the national shapes a person writes are read, never any run of digits: a UK number,
# 0 then ten digits grouped 5+6, 4+3+4, 3+4+4 or 5+3+3; a North American one, (xxx)
# xxx-xxxx or xxx-xxx-xxxx, whose area code and exchange start 2 to 9. A digit, a letter,
# a colon, a slash or a hyphen either side, or a dot joined to more, is a version, a time,
# an address or an id, never a phone; a full stop that ends the sentence is not.
# Fiction ranges are allowed: Ofcom's 07700 900000-900999 drama range and the
# NANP 555-0100 to 555-0199 block.
_EDGE_L, _EDGE_R = r"(?<![\w+.:/-])", r"(?![\w:/-]|\.\w)"
PHONE = re.compile(
    r"\+\d[\d .()-]{8,20}\d"
    + "|" + _EDGE_L + r"0[1-9](?:\d{3}[ -]?\d{6}|\d{2}[ -]?\d{3}[ -]?\d{4}|\d[ -]?\d{4}[ -]?\d{4}"
    r"|\d{3} \d{3} \d{3})" + _EDGE_R
    + "|" + r"(?<![\w+.:/(-])\([2-9]\d{2}\) ?[2-9]\d{2}[-. ]\d{4}" + _EDGE_R
    + "|" + _EDGE_L + r"[2-9]\d{2}-[2-9]\d{2}-\d{4}" + _EDGE_R)
FICTION_PHONE = re.compile(r"^(?:\+?44\s*\(?0?\)?\s*|0)7700\s*900\s*\d{3}$|555[ .-]?01\d\d$|"
                           r"12345678")
# Every range Ofcom reserves for drama (each a thousand numbers: the national number's first
# eight digits, then any three), not only 07700 900: the app's invented examples use London's
# and Manchester's, and the daily look at the public app called them a leak every day (a
# person's chats, 2026-12).
OFCOM_DRAMA = ("02079460", "01134960", "01144960", "01154960", "01164960", "01174960",
               "01184960", "01214960", "01314960", "01414960", "01514960", "01614960",
               "02896496", "02920180", "01632960", "07700900", "08081570", "09098790",
               "03069990")


def fiction_phone(written: str) -> bool:
    """Is this number one reserved for fiction, however it is written: an Ofcom drama number,
    or the US 555-0100 to 555-0199 block?"""
    if FICTION_PHONE.search(written.strip()):
        return True
    digits = re.sub(r"\D", "", written)
    uk = "0" + digits[2:] if digits.startswith("44") and written.strip().startswith("+") \
        else digits
    if len(uk) == 11 and uk.startswith(OFCOM_DRAMA):
        return True
    nanp = digits[1:] if len(digits) == 11 and digits.startswith("1") else digits
    return len(nanp) == 10 and nanp[3:8] == "55501"

LINKEDIN = re.compile(r"linkedin\.com/in/([A-Za-z0-9_%-]+)", re.I)
# An example handle may carry an accented letter percent-encoded ("example-ren%C3%A9e"):
# its two hex digits are the letter, not a real profile's number.
PLACEHOLDER_HANDLE = re.compile(r"^(?:example|your|yourname|your-name|your-handle|yourprofile|"
                                r"your-profile|handle|someone|name|person|"
                                r"example-(?:[a-z-]|%[0-9a-f]{2})+|"
                                r"(?:[a-z-]|%[0-9a-f]{2})+-example)$", re.I)

# Binary files the app may carry: vendored fonts and TeX packages, the two compiled
# example documents, which hold only placeholders, and the README's pictures of the page,
# drawn from the test sample, where every name is invented (2026-10-26).
BINARY_OK = tuple(_regex(g) for g in (
    "cover_letters/OpenFonts/**", "texmf/**", "**/*.ttf", "**/*.otf", "**/*.pfb",
    "**/*.tfm", "**/*.enc", "**/*.vf", "docs/images/**",
))

# The app's own allowances. Kept tiny on purpose: every line is a decision.
ALLOW = (
    # The one permitted mention of the maintainer: the copyright credit.
    ("LICENSE", r"^Copyright \(c\) \d{4}(?:-\d{4})? .*$"),
    # The app's own address is not a leak, in any letter case: GitHub reads owner and
    # repository names without regard to case, so a test that the app is still the app in
    # capitals names nobody new (2026-10-25). Only the whole address is set aside.
    ("**", r"(?i)github\.com/aranculleton/last-job-search(?![-\w])"),
    ("**", r"(?i)aranculleton/last-job-search(?![-\w])"),
    # And the same address in GitHub's "make a copy" link, which names the owner and the
    # repository as two values (2026-10-26).
    ("**", r"(?i)template_owner=aranculleton&template_name=last-job-search(?![-\w])"),
    ("**", r"(?i)aranculleton%2Flast-job-search(?![-\w])"),
    # And as GitHub's own tools take it, the owner as a value of its own: "owner <the app's
    # owner>, repo last-job-search" (the weekly builder's steps and app_bug.py's, 2026-11-11).
    # The owner is public in the app's address; only that use is set aside. Taken from the
    # address, so this line names nobody on its own.
    ("**", r"(?i)\bowner[\s:=\"']+" + "aranculleton/last-job-search".split("/")[0] + r"(?![-\w])"),
    # Nor is the address of openroles, the app's employer-board reader published as its
    # own library and vendored in tools/openroles/.
    ("**", r"(?i)github\.com/aranculleton/openroles(?![-\w])"),
    ("**", r"(?i)aranculleton/openroles(?![-\w])"),
    # Unmodified TeX Live packages carry their CTAN authors' public addresses.
    ("texmf/**", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+"),
    # The families of interchangeable tools name software, not employers: only each
    # ("Product", r"pattern") entry is set aside, and every comment and other line in
    # the file is still read.
    ("tools/bridges.py", r'\("[^"\n]{1,40}", r"[^"\n]*"\)'),
    # A PDF's own two-letter text operators (the ones that set, move and show text), quoted
    # where the design check reads a page's text positions: an employer's short name can
    # share those letters.
    # Only the quoted operator is set aside, and every other word in the file is read.
    ("tools/design_check.py", r'"T[dDfLmjJ*]"'),
)

# The market tables (tools/markets/, read by /setup) are public facts about job markets,
# and they name the national job boards of many countries. A board's name can be on the
# maintainer's own denylist (a portal they built for themselves, an employer they applied
# to that also runs a board), so inside these files, and only there, a board's name and its
# own address are set aside where the board names its own site (a pay source's entry too,
# in the same shape): the name agrees with a
# label of the address ("Job Bank", www.jobbank.gc.ca). Nothing else in the files is: a
# person's name, an email, an employer or a contact id written in them still fails, and so
# does a board whose name is not its address's.
MARKETS = _regex("tools/markets/**.json")
_BOARD_SITE = re.compile(r'"name":\s*"([^"\\\n]{1,80})",[\s+]*"url":\s*"https://([A-Za-z0-9.-]+)')
# Address labels that say nothing about whose site it is.
_GENERIC_LABELS = {"www", "jobs", "job", "careers", "career", "work", "app", "search", "apply",
                   "gov", "govt", "gouv", "gob", "gc", "co", "com", "org", "net", "ac", "edu",
                   "info", "online", "portal", "web", "site", "my", "the"}
_SECOND_LEVEL = {"co", "com", "gov", "gc", "gob", "gouv", "govt", "org", "net", "ac", "edu",
                 "or", "ne", "go", "nic", "mil"}


def _site(host: str) -> str:
    """The part of an address its owner registered: eluta.ca, jobbank.gc.ca, seek.com.au."""
    labels = host.lower().strip(".").split(".")
    keep = 3 if len(labels) >= 3 and len(labels[-1]) == 2 and labels[-2] in _SECOND_LEVEL else 2
    return ".".join(labels[-keep:])


def _agrees(name: str, host: str) -> bool:
    """Whether a board's name is its own address's: a label of the address that is not a
    generic word, four letters or more, makes up at least half of the name's letters."""
    folded = re.sub(r"[^a-z0-9]", "", plain(name).lower())
    for label in host.lower().split("."):
        if len(label) >= 4 and label not in _GENERIC_LABELS and label in folded \
                and 2 * len(label) >= len(folded):
            return True
    return False


def market_allowance(text: str) -> re.Pattern | None:
    """For a market table (or its lines in a patch): a pattern that blanks each board's name
    and its own address in a URL, for the boards whose name agrees with their address."""
    parts = []
    for name, host in _BOARD_SITE.findall(text):
        if not _agrees(name, host):
            continue
        parts.append(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])")
        parts.append(r"(?<=//)(?:[A-Za-z0-9-]+\.)*" + re.escape(_site(host)) + r"(?![A-Za-z0-9-])")
    return re.compile("|".join(dict.fromkeys(parts)), re.I) if parts else None


SKIP_DIRS = {".git", "node_modules", "__pycache__", ".pytest_cache", ".ruff_cache", ".venv", "venv"}


def _is_binary(data: bytes) -> bool:
    return b"\0" in data[:8192]


def load_tokens(path: str | None) -> list[tuple[re.Pattern, int]]:
    lines: list[str] = []
    if path:
        with open(path, encoding="utf-8") as fh:
            lines += fh.read().splitlines()
    lines += os.environ.get("LJS_LEAK_TOKENS", "").splitlines()
    return tokens_from(lines)


def tokens_from(lines: list[str]) -> list[tuple[re.Pattern, int]]:
    """The denylist's patterns from its lines, each numbered by its line: what a finding's
    "denylist entry N" names."""
    out = []
    for n, raw in enumerate(lines, 1):
        t = raw.strip()
        if not t or t.startswith("#"):
            continue
        exact = t.startswith("=")
        body = unicodedata.normalize("NFC", t[1:] if exact else t)
        for form in dict.fromkeys((body, plain(body))):
            out.append((re.compile(_token_regex(form), 0 if exact else re.I), n))
    return out


# A name loses its accents on the way into a filename, a slug or a contact id ("Zoë
# Quillfeather" becomes zoe_quillfeather, "Søren" soren), and an entry matched only as
# the list held it. Letters with no accent to strip are spelled out. One way only: a
# plain entry does not find an accented word, since the app's invented "Renée" would
# then fail the scan of everybody called Renee.
_SPELLED = str.maketrans({"ø": "o", "Ø": "O", "ł": "l", "Ł": "L", "æ": "ae", "Æ": "AE",
                          "œ": "oe", "Œ": "OE", "ß": "ss", "đ": "d", "Đ": "D", "ð": "d",
                          "Ð": "D", "þ": "th", "Þ": "Th", "ı": "i"})


def plain(text: str) -> str:
    """`text` with its accents taken off, the way a slug or a filename writes it."""
    if text.isascii():
        return text
    decomposed = unicodedata.normalize("NFKD", text.translate(_SPELLED))
    return "".join(c for c in decomposed if not unicodedata.combining(c))


# A name reaches a file in more shapes than the way it is written: in a filename
# (First_Last_CV.pdf), a slug (first-last), a handle (firstlast) or an email's
# local part (first.last). So an entry's edges are any non-alphanumeric, not \w,
# which counts "_" as part of a word and let "First_Last_CV" through; and the
# gaps between its words match a space, "_", "-", "." or nothing at all.
_GAP = r"[\s_.\-]*"


def _token_regex(t: str) -> str:
    words = [re.escape(w) for w in t.split()]
    return r"(?<![A-Za-z0-9])" + _GAP.join(words) + r"(?![A-Za-z0-9])"


def load_allow(path: str | None) -> list[tuple[re.Pattern, re.Pattern]]:
    rules = list(ALLOW)
    if path:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.rstrip("\n")
                if line and not line.startswith("#") and "\t" in line:
                    g, rx = line.split("\t", 1)
                    rules.append((g, rx))
    return [(_regex(g), re.compile(rx)) for g, rx in rules]


def _key(pat: re.Pattern) -> str:
    """An entry's longest word, lowercased. Every word of an entry is in any
    text it matches, so a file whose lowercased text lacks this word cannot
    match the entry, and a substring test costs almost nothing."""
    body = pat.pattern[len(r"(?<![A-Za-z0-9])"):-len(r"(?![A-Za-z0-9])")]
    words = [re.sub(r"\\(.)", r"\1", w) for w in body.split(_GAP)]
    return max(words, key=len).lower()


def _walk(tree: str, skip=SKIP_DIRS):
    for dp, dns, fns in os.walk(tree):
        dns[:] = sorted(d for d in dns if d not in skip)
        for fn in sorted(fns):
            yield os.path.join(dp, fn)


def _files(tree: str, skip: bool = True):
    """Every file a tree scan reads. A folder in SKIP_DIRS is what a working copy builds
    for itself and git ignores; a committed file in one is pushed all the same. So in a
    checkout git's own list of tracked files is read too, and a tree that is an export
    (build_app, app_watch: nothing but committed files) skips nothing but .git. A
    committed venv/notes.txt passed both, where CI's --git scan found it (2026-10-25)."""
    seen = set()
    for full in _walk(tree, SKIP_DIRS if skip else {".git"}):
        seen.add(os.path.normcase(full))
        yield full
    if not (skip and os.path.exists(os.path.join(tree, ".git"))):
        return
    out = subprocess.run(["git", "-C", tree, "ls-files", "-z", "--cached"],
                         capture_output=True).stdout
    for rel in sorted(set(out.decode("utf-8", "replace").split("\0")) - {""}):
        full = os.path.join(tree, rel)
        if os.path.normcase(full) not in seen and os.path.isfile(full):
            yield full


def _committable(tree: str):
    """What git would commit: tracked files and new ones it does not ignore.

    A working tree holds build output (compiled PDFs, lock files) that is
    ignored and can never be pushed; scanning it reports leaks that are not.
    """
    out = subprocess.run(["git", "-C", tree, "ls-files", "-z", "--cached", "--others",
                          "--exclude-standard"], capture_output=True, check=True).stdout
    for rel in sorted(set(out.decode("utf-8").split("\0")) - {""}):
        full = os.path.join(tree, rel)
        if os.path.isfile(full):
            yield full


def scan(tree: str, tokens, allow, show: bool = False, git: bool = False,
         export: bool = False) -> list[str]:
    """Findings in `tree`: what git would commit (`git`), every file of an export
    (`export`: nothing in it is a working copy's own), or a working tree's files and
    everything it has committed."""
    findings: list[str] = []
    keyed = [(_key(pat), (pat, n)) for pat, n in tokens]
    for full in (_committable(tree) if git else _files(tree, skip=not export)):
        rel = os.path.relpath(full, tree).replace(os.sep, "/")
        if is_personal(rel):
            findings.append(f"{rel}: personal path (tools/personal_paths.py)")
            continue
        with open(full, "rb") as fh:
            data = fh.read()
        if _is_binary(data):
            if not any(r.match(rel) for r in BINARY_OK):
                findings.append(f"{rel}: binary file that cannot be scanned and is not allowlisted")
            continue
        text = data.decode("utf-8", errors="replace")
        rules = [rx for g, rx in allow if g.match(rel)]
        if MARKETS.match(rel):
            boards = market_allowance(text)
            rules += [boards] if boards else []
        findings += _scan_text(rel, text, rules, keyed, show)
    return findings


def scan_text(paths: list[str], tokens, show: bool = False) -> list[str]:
    """The same checks on text that never sits in the tree: a pull request description,
    commit messages. A public repo's PR descriptions and history are as public as its
    files, and a name written there once (2026-10-18) was never scanned."""
    keyed = [(_key(pat), (pat, n)) for pat, n in tokens]
    # The allowances that hold anywhere (the app's own address and openroles'), so a PR
    # or a commit that links the app is not a leak. In a patch (`git log -p`), the lines of
    # each file's hunks take that file's own allowances too, as the tree scan gives them:
    # a PDF operator the design check names passed the tree and failed its own commit's
    # diff (2026-10-25). A commit's message takes only the ones that hold anywhere.
    anywhere = [re.compile(rx) for g, rx in ALLOW if g == "**"]
    per_file = [(_regex(g), re.compile(rx)) for g, rx in ALLOW if g != "**"]
    # A hunk's header numbers are line numbers, never anything written: one matched a short
    # number on the denylist (2026-10-29). Only the numbers are set aside; the function name
    # git prints after them is still read.
    hunk = re.compile(r"^@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@")
    out: list[str] = []
    for p in paths:
        with open(p, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        name = os.path.basename(p)
        for start, rel, chunk in _patch_chunks(text):
            rules = anywhere + [rx for g, rx in per_file if rel and g.match(rel)]
            rules += [hunk] if rel else []
            if rel and MARKETS.match(rel):
                boards = market_allowance(chunk)
                rules += [boards] if boards else []
            for f in _scan_text(name, chunk, rules, keyed, show):
                head, ln, rest = f.split(":", 2)
                out.append(f"{head}:{int(ln) + start}:{rest}")
    return out


_PATCH_FILE = re.compile(r"^(?:diff --git a/\S+ b/(\S+)|\+\+\+ b/(\S+))$")


def _patch_chunks(text: str):
    """(lines before it, the file its lines belong to or None, its text) for each run of
    lines in one file's hunks; the whole text as one chunk when it is not a patch."""
    lines = text.splitlines()
    chunks, start, rel = [], 0, None
    for i, line in enumerate(lines):
        m = _PATCH_FILE.match(line)
        new = (m.group(1) or m.group(2)) if m else (None if line.startswith("commit ") else rel)
        if new != rel:
            chunks.append((start, rel, "\n".join(lines[start:i])))
            start, rel = i, new
    chunks.append((start, rel, "\n".join(lines[start:])))
    return [c for c in chunks if c[2]]


_RUN = re.compile(r"[a-z0-9]+")
_HELD: dict = {}


def _lines_holding(word: str, lines: list[str]) -> list[int]:
    """The indexes of the lines whose lowercased text holds `word`, found by searching the
    whole text once rather than line by line."""
    key = id(lines)
    got = _HELD.get(key)
    if got is None or got[0] is not lines:
        import bisect
        low = "\n".join(ln.lower() for ln in lines)
        starts, pos = [], 0
        for ln in lines:
            starts.append(pos)
            pos += len(ln.lower()) + 1
        got = (lines, low, starts, bisect)
        _HELD.clear()
        _HELD[key] = got
    _l, low, starts, bisect = got
    out, at = [], low.find(word)
    while at != -1:
        j = bisect.bisect_right(starts, at) - 1
        if not out or out[-1] != j:
            out.append(j)
        at = low.find(word, starts[j + 1] if j + 1 < len(starts) else len(low))
    return out


def _scan_text(rel: str, text: str, rules, keyed, show: bool) -> list[str]:
    findings: list[str] = []
    # One way of writing each accented letter, the list's: "e" and a combining accent is "é".
    text = unicodedata.normalize("NFC", text)
    # Only the entries whose longest word is somewhere in the file run
    # at all: a handful, against 1,200 on every line.
    low = text.lower()
    # A one-word entry of letters and digits alone is looked up among the file's own such
    # words: it matches only with no letter or digit either side. An entry of several words
    # may be written run together ("ZorblaxQuux"), and any other is found the slow way. Each
    # entry's search of the whole text was most of the time (2026-12-09).
    # A word of letters and digits sits inside one of the file's runs of them, so the
    # file's distinct runs, far shorter than the file, are searched instead.
    runs = set(_RUN.findall(low))
    distinct = "\n".join(runs)
    present = [(k, t) for k, t in keyed
               if (k in distinct if _RUN.fullmatch(k) else k in low)
               and (_GAP in t[0].pattern or not _RUN.fullmatch(k) or k in runs)]
    lines = text.splitlines()
    # Each entry is tried only on the lines that hold its longest word, the same test the
    # file passed: every entry on every line was 70 million searches for the maintainer's
    # 1,200 entries, and the watch of the public app never finished (2026-12-09).
    on_line: dict[int, list] = {}
    for i, (k, t) in enumerate(present):
        for j in _lines_holding(k, lines):
            on_line.setdefault(j, []).append((i, t))
    kept = []                      # each line after the allowances, for the joined pass
    for ln, line in enumerate(lines, 1):
        for rx in rules:
            line = rx.sub(" ", line)
        kept.append(line)
        for m in EMAIL.finditer(line):
            dom = m.group(1).lower()
            if not any(dom == d or dom.endswith("." + d) for d in SAFE_EMAIL_DOMAINS):
                findings.append(f"{rel}:{ln}: email address" + (f" {m.group(0)}" if show else ""))
        for m in PHONE.finditer(line):
            digits = re.sub(r"\D", "", m.group(0))
            if 10 <= len(digits) <= 15 and not fiction_phone(m.group(0)):
                findings.append(f"{rel}:{ln}: phone number" + (f" {m.group(0)}" if show else ""))
        for m in LINKEDIN.finditer(line):
            h = m.group(1)
            if not PLACEHOLDER_HANDLE.match(h) and not h.startswith(("<", "%", "[")):
                findings.append(f"{rel}:{ln}: LinkedIn profile" + (f" {h}" if show else ""))
        hit = set()                # an entry's forms report its line once
        for _i, (pat, n) in on_line.get(ln - 1, ()):
            m = None if n in hit else pat.search(line)
            if m:
                hit.add(n)
                findings.append(f"{rel}:{ln}: denylist entry {n}" + (f" ({m.group(0)})" if show else ""))
    findings += _across_lines(rel, kept, present, show)
    return findings


# A comment wraps where the editor wraps it, so "a Harbour\n# Freight one"
# carries a two-word name no single line holds. The joined pass reads the file as
# one line, each line's indentation and comment marker taken off, and reports a
# multi-word entry only where its match spans a line break (the line pass already
# reported the rest).
_LEAD = re.compile(r"^\s*(?:#+|//+|/?\*+|>+|--+|;+)?\s*")


def _across_lines(rel: str, lines: list[str], tokens, show: bool) -> list[str]:
    """`tokens`: (its longest word, (pattern, n)) for each entry the file holds."""
    import bisect
    out, joined, starts = [], [], []
    pos = 0
    for line in lines:
        piece = _LEAD.sub("", line).rstrip()
        starts.append(pos)
        joined.append(piece)
        pos += len(piece) + 1
    text = " ".join(joined)
    found = []
    seen = set()                   # two forms of an entry, one match: reported once
    for key, (pat, n) in tokens:
        if _GAP not in pat.pattern:
            continue                   # one-word entries cannot straddle a line break
        # Read only around the lines holding the entry's longest word, which any match
        # holds whole (a gap falls between words, never inside one): the whole file once
        # an entry was most of the watch's time (2026-12-09). As many lines either side as the
        # entry has words, so one wrapped a word a line is still read whole (two either side
        # missed an entry of four or more words, the review of 4.20.0).
        span = max(2, pat.pattern.count(_GAP) + 1)
        for j in _lines_holding(key, joined):
            a = starts[max(0, j - span)]
            b = starts[min(len(joined) - 1, j + span)] + len(joined[min(len(joined) - 1, j + span)])
            for m in pat.finditer(text, a, b):
                if (n, m.start()) in seen:
                    continue
                seen.add((n, m.start()))
                first = bisect.bisect_right(starts, m.start()) - 1
                last = bisect.bisect_right(starts, m.end() - 1) - 1
                if first != last:
                    found.append((m.start(), n, first, m.group(0)))
    # In the order a whole-file read finds them: entry by entry, each by where it starts.
    order = {n: i for i, (_k, (_p, n)) in enumerate(tokens)}
    for _start, n, first, said in sorted(found, key=lambda f: (order[f[1]], f[0])):
        out.append(f"{rel}:{first + 1}: denylist entry {n} (across a line break)"
                   + (f" ({said})" if show else ""))
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("tree", nargs="?")
    ap.add_argument("--text", nargs="+", metavar="FILE",
                    help="scan these files as text instead of a tree: a PR description, "
                         "commit messages")
    ap.add_argument("--tokens", help="denylist file, one token per line")
    ap.add_argument("--allow", help="extra allowances, path-glob<TAB>regex per line")
    ap.add_argument("--show", action="store_true", help="print matched text (never in CI)")
    ap.add_argument("--git", action="store_true",
                    help="scan only what git would commit (tracked, and new files not ignored)")
    a = ap.parse_args(argv)
    if a.text:
        tokens = load_tokens(a.tokens)
        findings = scan_text(a.text, tokens, show=a.show)
        for f in findings:
            print(f)
        print(f"leak_scan: {len(findings)} finding(s) in {len(a.text)} text file(s); "
              f"{len(tokens)} denylist entries checked", file=sys.stderr)
        return 1 if findings else 0
    if not a.tree or not os.path.isdir(a.tree):
        print(f"leak_scan: no such directory {a.tree or '(none given)'}", file=sys.stderr)
        return 2
    tokens = load_tokens(a.tokens)
    findings = scan(a.tree, tokens, load_allow(a.allow), show=a.show, git=a.git)
    for f in findings:
        print(f)
    print(f"leak_scan: {len(findings)} finding(s); {len(tokens)} denylist entries checked",
          file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
