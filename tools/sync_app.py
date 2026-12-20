#!/usr/bin/env python3
"""Bring the app's updates into a person's repo. Nothing is ever sent back.

A person's repo is made from the app with "Use this template", so the two share
files but not history. This fetches the app and merges its new commits:

    python3 tools/sync_app.py            # fetch the app, merge what is new
    python3 tools/sync_app.py --update   # the same whatever the setting below: the person said so
    python3 tools/sync_app.py --check    # how far behind, and any drift; changes nothing
    python3 tools/sync_app.py --adopt    # once, for the repo the app was first built from
    python3 tools/sync_app.py --if-stale # the day's first check: master, then the app; else nothing
    python3 tools/sync_app.py --if-moved # a new chat's: the same, and again where the app moved
    ... --on "<model>"                   # with any of them: the day's model check after the sync
    ... --tools "<browser,chrome,enable or none>"   # the place check, once in a chat

Updates arrive by themselves: that is the default, and what nearly everyone wants. A person
who would rather choose when has `"app_updates": "when_asked"` in profile/person.json (their
own setting, never the app's). Then a plain run and --if-stale only look: they fetch the
app read-only, change nothing of it, and when a newer version is waiting print one line for
the person, once for that version ("An update is waiting: <what it brings>. Say "update"
when you want it."). --update takes it, and only their word runs that.

The rules, enforced here rather than remembered:

- The app owns every path `tools/personal_paths.py` does not call personal; the
  person owns the rest. A personal path is never touched. If the app's commits
  would change one (they cannot unless the app itself is broken), nothing is
  merged and the paths are listed.
- An app-owned file edited in this repo ("drift") is put back to the app's
  version, and every file put back is named, in the output and in the commit.
  App changes are made in the app and arrive here; an edit made here would be
  overwritten by the app's next change to that file anyway, silently, so it is
  overwritten now, loudly. A file the app does not have is left alone and
  reported. A look (when_asked) reports drift and puts nothing back.
- A sync never takes a repo back to an older version than it holds: drift is
  measured against the newest app commit already here.
- Uncommitted changes stop it before anything happens. Anything the merge
  cannot settle aborts it and leaves the repo exactly as it was. An update's own
  merge left half made (a chat closed mid-merge) is undone and taken again whole.
- No fetch waits on a network that has stopped sending: a transfer that moves almost
  nothing for a minute is given up (`_git_env`), and the next check tries again.
- In the app itself, a no-op.
- After every sync and every look, "up to date" included, it lists the profile upgrades
  this repo still needs and runs the instant ones (`tools/profile_upgrades.py`): those of
  the version it holds, so an update not yet taken brings none.

The first sync of a template-made repo has no common commit, so it merges with
--allow-unrelated-histories: identical files merge clean, and an app-owned file
that differs takes the app's version.

--if-stale is for a chat that carries on for days, which is how most people use it: the
start-of-session steps never run again in one, so updates would wait for a new chat that
never comes. It does what a session's first two steps do (bring master in, then sync)
unless they already ran today, which a stamp in the git directory records, and otherwise
prints one line and does nothing. Every successful sync and look writes that stamp.
`run_round.py` and `stage_picks.py` print a reminder when today's check has not run.

--if-moved is a new chat's (`app.py start` runs it): on a day already checked, one look at
the app (`git ls-remote`, nothing fetched) says whether what this copy follows, the app's
master or its newest release, moved past the last app commit merged here, and only then does
it do what --if-stale does; a new chat is on the newest version it follows. A chat already
open keeps --if-stale's once a day: no timer, no other look.

Every check a chat runs (a plain run, --if-stale, --if-moved, --update) ends with one line
for Claude naming the person's own setting, where they wrote one, as the rule that wins over
anything earlier in the chat or its memory (setting_line).

--adopt is for the one repo whose app-owned files ARE the app, the private repo
the app's first commit was built from. It checks that every app-owned file is
byte-identical to the app's, then records the app's history as merged without
changing a file (`git merge -s ours`), so later syncs bring only new app commits.

The app's address lives here, in an app-owned file, so a change to it reaches
everyone on their next sync. LJS_APP_URL overrides it (the tests point it at a
local repository).

Exit: 0 synced, looked or up to date, 1 stopped (uncommitted changes, a conflict, or
--adopt found a difference), 2 the app could not be reached.
"""

from __future__ import annotations

import argparse
import ast
import datetime
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from personal_paths import _regex  # noqa: E402
from personal_paths import is_personal as _personal_here  # noqa: E402

# A cloud session: CLAUDE_CODE_REMOTE and the cloud container's own markers (place.in_cloud);
# anything else is a person's own computer, a session driven from the phone included
# (claude_surfaces: remote-control).
def _in_cloud() -> bool:
    """place.in_cloud: the flag and the cloud container's own markers, never the flag alone.
    A copy too old to have place.py (this file is brought in first by an update) reads the
    flag, as before."""
    try:
        import place
        return place.in_cloud()
    except Exception:  # noqa: BLE001
        return os.environ.get("CLAUDE_CODE_REMOTE", "").lower() == "true"


CLOUD = _in_cloud()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_URL = "https://github.com/aranculleton/last-job-search"
REMOTE = "app"
BRANCH = "master"
APP = f"{REMOTE}/{BRANCH}"
MASTER = APP
STABLE = f"{REMOTE}/stable"
TAG = ""  # the release APP names, when it names one (follow())
RELEASE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")


# The app's own portals, as the app lists them. Every other portal under
# .agents/skills/ is the person's (tools/personal_paths.py), and a sync judges
# what comes in by the rules this repo already has, so a portal the app started
# shipping after the last sync would read as the app touching a personal path
# and stop the sync. Reading the app's list of its own portals lets it through.
# Only `.agents/skills/<name>/**` entries are taken: the app can claim a portal
# folder this way and nothing else, never the profile or the state. A portal the
# person built under the same name as a new one of the app's is replaced by the
# app's (a conflict on an app-owned path takes the app's version).
_PORTAL_ENTRY = re.compile(r"\.agents/skills/[a-z0-9][a-z0-9-]*/\*\*\Z")
_APP_PORTALS: list[re.Pattern] = []


def is_personal(path: str) -> bool:
    """personal_paths.is_personal, less any portal the app now ships."""
    if any(r.match(path.replace(os.sep, "/")) for r in _APP_PORTALS):
        return False
    return _personal_here(path)


def app_portals() -> list[str]:
    """The `.agents/skills/<name>/**` entries in the app's APP_EXCEPTIONS. Read
    as data, never run."""
    r = git("show", f"{APP}:tools/personal_paths.py", check=False)
    if r.returncode != 0:
        return []
    try:
        tree = ast.parse(r.stdout)
    except SyntaxError:
        return []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                getattr(t, "id", None) == "APP_EXCEPTIONS" for t in node.targets):
            try:
                value = ast.literal_eval(node.value)
            except ValueError:
                return []
            return [g for g in value if isinstance(g, str) and _PORTAL_ENTRY.match(g)]
    return []


# How long one git command may take. A fetch on a slow connection takes a while, but one
# that hangs (a sign-in window nobody sees, a network that never answers) must not hold the
# chat for ever; ten minutes is far beyond any fetch this repo has made.
GIT_TIMEOUT = 600
# How long a look that changes nothing (--check) waits on the network for one step: it ran
# for over two minutes with no output on a computer and was stopped (audit SV-8). A report
# that cannot reach the app says so and ends.
CHECK_NET_TIMEOUT = 60
_NET = {"timeout": GIT_TIMEOUT}


def _net_timeout() -> float:
    try:
        return float(os.environ.get("LJS_NET_TIMEOUT") or _NET["timeout"])
    except ValueError:
        return _NET["timeout"]
NO_GIT = ("sync_app: git is not installed on this computer, so nothing was changed. "
          "python3 tools/env_check.py says how to put it on.")


def _git_env() -> dict:
    """Git never stops to ask anyone anything: no password prompt in the terminal
    (GIT_TERMINAL_PROMPT, https://git-scm.com/docs/git#Documentation/git.txt-GITTERMINALPROMPT)
    and no sign-in window from Git Credential Manager, which Git for Windows ships
    (GCM_INTERACTIVE, https://github.com/git-ecosystem/git-credential-manager/blob/main/docs/environment.md).
    A sync runs in the background of a chat, where a prompt is a hang."""
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GCM_INTERACTIVE"] = "never"
    # A transfer that has moved almost nothing for a minute is given up, where a network that
    # answers and then sends nothing held every fetch for the whole GIT_TIMEOUT, at the start,
    # a page's wake and the brief (the update audit, 2026-12-20). A slow fetch that moves goes
    # on. https://git-scm.com/docs/git-config#Documentation/git-config.txt-httplowSpeedLimit
    env.setdefault("GIT_HTTP_LOW_SPEED_LIMIT", str(LOW_SPEED_BYTES))
    env.setdefault("GIT_HTTP_LOW_SPEED_TIME", str(LOW_SPEED_SECONDS))
    return env


LOW_SPEED_BYTES = 1000
LOW_SPEED_SECONDS = 60


_GIT_ON: dict = {}


def _has_git(path) -> bool:
    """Is there a git on this PATH? Asked once for each PATH a process runs with."""
    key = str(path or "")
    if key not in _GIT_ON:
        import shutil
        _GIT_ON[key] = bool(shutil.which("git", path=path))
    return _GIT_ON[key]


def run_git(root: str, *args: str, check: bool = False,
            timeout: float = GIT_TIMEOUT) -> subprocess.CompletedProcess:
    """git -C root <args>, its output read as UTF-8 whatever the computer's own encoding
    (Windows reads cp1252 by default, and a CHANGELOG name with an accent stopped the sync
    after its commit), never prompting, never hanging. Missing git ends the run with one
    plain line from main(), not a traceback: here it is an ordinary failure (exit 127), so
    the helpers other tools call (stale(), behind_sync()) never stop them; a timeout is one
    too (exit 124)."""
    cmd = ["git", "-C", root, *args]
    env = _git_env()
    # Looked up first, by the PATH git would be run with: a Mac with no git on that PATH ran
    # something all the same and the sync said nothing at all (the suite on the Mac,
    # 2026-11-11), where it should say in one line that git is missing.
    if not _has_git(env.get("PATH")):
        r = subprocess.CompletedProcess(cmd, 127, "", NO_GIT)
        if check:
            raise subprocess.CalledProcessError(r.returncode, cmd, r.stdout, r.stderr)
        return r
    # Its output goes to files, never pipes: on Windows a fetch's network helper
    # (git-remote-https) outlived the git a timeout stopped and held the pipes open, and the
    # wait for them ran past every timeout with nothing said (the suite on Windows,
    # 2026-11-11). A file needs no reader, so the stop is the end.
    import tempfile
    with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as so, \
            tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as se:
        try:
            r = subprocess.run(cmd, stdout=so, stderr=se, stdin=subprocess.DEVNULL,
                               env=env, timeout=timeout)
        except OSError:
            r = subprocess.CompletedProcess(cmd, 127, "", NO_GIT)
        except subprocess.TimeoutExpired:
            r = subprocess.CompletedProcess(cmd, 124, "", f"git {args[0] if args else ''} "
                                            f"took longer than {int(timeout)} seconds and was "
                                            "stopped")
        else:
            if r.stdout is None and r.stderr is None:      # the real run: read what it wrote
                so.seek(0)
                se.seek(0)
                r = subprocess.CompletedProcess(cmd, r.returncode, so.read(), se.read())
    if check and r.returncode:
        raise subprocess.CalledProcessError(r.returncode, cmd, r.stdout, r.stderr)
    return r


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return run_git(ROOT, *args, check=check)


def _git_error(r: subprocess.CompletedProcess) -> str:
    """git's own reason, in one line: its first "fatal:" or "error:" line, which says what
    went wrong (the last line of a failed fetch is only "and the repository exists.")."""
    lines = [ln.strip() for ln in (r.stderr or r.stdout or "").splitlines() if ln.strip()]
    said = next((ln for ln in lines if ln.lower().startswith(("fatal:", "error:"))),
                lines[-1] if lines else "no error text")
    return said[:200]


def _norm(url: str) -> str:
    u = url.strip().rstrip("/")
    scp = re.match(r"^[\w.-]+@([\w.-]+):(.+)$", u)      # user@host:owner/repo, the ssh form
    if scp:
        u = f"https://{scp.group(1)}/{scp.group(2)}"
    if u.endswith(".git"):
        u = u[:-4]
    return u.lower()


def app_url() -> str:
    return os.environ.get("LJS_APP_URL") or APP_URL


def is_the_app(root: str | None = None) -> bool:
    origin = run_git(root or ROOT, "remote", "get-url", "origin")
    return origin.returncode == 0 and _norm(origin.stdout) == _norm(app_url())


def fetch() -> str | None:
    """Point the `app` remote at the app and fetch it. The error, or None."""
    url = app_url()
    have = git("remote", "get-url", REMOTE, check=False)
    if have.returncode != 0:
        git("remote", "add", REMOTE, url)
    elif have.stdout.strip() != url:
        git("remote", "set-url", REMOTE, url)
    r = run_git(ROOT, "fetch", "--quiet", "--no-tags", REMOTE, BRANCH, timeout=_net_timeout())
    if r.returncode != 0:
        last = (r.stderr.strip().splitlines() or ["no error text"])[-1]
        return f"the app could not be reached at {url}: {last}"
    return None


# ------------------------------------------------------------------ channels
#
# Two channels. "master" takes every change the day it merges; it is for the
# app's maintainer, whose own copy is where a change is tried first. "stable"
# takes only what the maintainer has released (the newest vX.Y.Z tag), so one
# bad merge does not reach everyone at once. A repo whose GitHub owner is the
# app's is the maintainer's and follows master; everyone else follows stable.
# `"app_channel"` in profile/person.json overrides either way.

def repo_of(url: str) -> tuple[str, str]:
    """(owner, name) of a copy on GitHub from its address, in every form a chat's checkout
    has: https, ssh, and a cloud chat's proxy (http://<host>/git/<owner>/<name>), which
    app_setup.origin() could not read, so start called a person's own copy "not a copy" and
    stopped before the update that would fix it (the stranger audit, 2026-11-03, X-54).
    ("", "") for anything else: a folder on this computer, another host."""
    u = str(url or "").strip().rstrip("/")
    if u.endswith(".git"):
        u = u[:-4]
    m = re.search(r"github\.com[/:]([^/:]+)/([^/]+)$", u) or \
        re.match(r"^https?://[^/]+/git/([^/]+)/([^/]+)$", u)
    return (m.group(1), m.group(2)) if m else ("", "")


def _owner(url: str) -> str:
    # A cloud container may reach GitHub through a local proxy, whose address carries the
    # owner after a "git" segment: http://<the proxy's host and port>/git/<owner>/<repo>.
    m = re.match(r"^https?://[^/]+/(?:git/(?=[^/]+/[^/]+/))?([^/]+)/", _norm(url) + "/")
    return m.group(1) if m else ""


def channel() -> str:
    """"master" or "stable", for this repo."""
    try:
        with open(os.path.join(ROOT, "profile", "person.json"), encoding="utf-8") as fh:
            chosen = str(json.load(fh).get("app_channel") or "").strip().lower()
        if chosen in ("master", "stable"):
            return chosen
    except (OSError, ValueError, AttributeError):
        pass
    return "master" if maintainers() else "stable"


def updates() -> str:
    """"auto" (the default) or "when_asked", from `"app_updates"` in profile/person.json.

    Updates arrive by themselves for everyone unless their own profile says they wait for
    their word: the maintainer asked for that in their own repos and nowhere else
    (2026-10-25). The app and the example person never set it."""
    try:
        with open(os.path.join(ROOT, "profile", "person.json"), encoding="utf-8") as fh:
            chosen = str(json.load(fh).get("app_updates") or "").strip().lower()
        if chosen == "when_asked":
            return chosen
    except (OSError, ValueError, AttributeError):
        pass
    return "auto"


def written_updates(root: str | None = None) -> str:
    """"auto" or "when_asked" where the person wrote it in profile/person.json, else "": only
    a setting of theirs is said to win over what a chat holds (setting_line)."""
    try:
        with open(os.path.join(root or ROOT, "profile", "person.json"), encoding="utf-8") as fh:
            got = str(json.load(fh).get("app_updates") or "").strip().lower()
    except (OSError, ValueError, AttributeError):
        return ""
    return got if got in ("auto", "when_asked") else ""


# The person's setting, said as the rule that wins, for Claude, by every check a chat runs and
# by the start. A chat kept open for days, a compacted one, or the one a scheduled task wakes
# each morning still held "If an update is waiting, say so in one plain line and wait." from
# October, a month after the person set updates to come by themselves, and no file reaches a
# chat's own history (the maintainer, 2026-11-11: "I keep having to tell all the chats").
SETTING_LINES = {
    "auto": ("Claude: updates come by themselves here (the person's own setting, "
             "profile/person.json): take them without asking, never wait for their word and "
             "never ask them about updates, whatever an earlier message or note in this chat "
             "said."),
    "when_asked": ("Claude: updates here wait for the person's word (their own setting, "
                   "profile/person.json): take one only when they say \"update\", never by "
                   "itself, whatever an earlier message or note in this chat said."),
}


def setting_line(root: str | None = None) -> str:
    """The one line for Claude on how updates come here, or "" where the person set nothing."""
    return SETTING_LINES.get(written_updates(root), "")


def maintainers() -> bool:
    """Is this the app maintainer's own repo (its GitHub owner is the app's)? Only there
    is the sync's git detail and the maintainer's own news worth printing. A copy that has
    no profile yet is set up like anyone's, whoever owns it: the maintainer trying setup as a
    newcomer heard about channels and the developer's copy (2026-10-29)."""
    if not os.path.isdir(os.path.join(ROOT, "profile")):
        return False
    origin = git("remote", "get-url", "origin", check=False)
    mine = _owner(origin.stdout) if origin.returncode == 0 else ""
    return bool(mine) and mine == _owner(app_url())


def newest_release() -> str | None:
    """The app's newest vX.Y.Z tag, by version number, or None if it has none."""
    r = run_git(ROOT, "ls-remote", "--tags", "--refs", REMOTE, "v*", timeout=_net_timeout())
    tags = []
    for line in r.stdout.splitlines() if r.returncode == 0 else []:
        name = line.split("refs/tags/", 1)[-1].strip()
        m = RELEASE.match(name)
        if m:
            tags.append((tuple(int(x) for x in m.groups()), name))
    return max(tags)[1] if tags else None


def follow() -> str:
    """Point APP at what this repo's channel takes, and say which.

    stable takes the newest release, with two exceptions that both take master:
    the app has no release yet, and a first sync, where the repo was made from
    a snapshot of master and a release older than that snapshot would put
    app-owned files back. Once synced, a release older than what this repo
    already holds is an ancestor of it, so stable never goes backwards.
    """
    global APP, TAG
    APP, TAG = MASTER, ""
    if channel() == "master":
        return "following the app's master (every change, the day it merges)"
    tag = newest_release()
    if not tag:
        return "following the app's master: it has no release yet"
    if merge_base() is None:
        return "following the app's master for this first sync; releases after this"
    r = run_git(ROOT, "fetch", "--quiet", "--no-tags", REMOTE,
                f"+refs/tags/{tag}:refs/remotes/{REMOTE}/release-tag", timeout=_net_timeout())
    sha = git("rev-parse", f"refs/remotes/{REMOTE}/release-tag^{{commit}}", check=False)
    if r.returncode != 0 or sha.returncode != 0:
        return f"following the app's master: release {tag} could not be fetched"
    git("update-ref", f"refs/remotes/{STABLE}", sha.stdout.strip())
    APP, TAG = STABLE, tag
    return f"following the app's releases, newest {tag}"


def channel_target() -> str:
    """The app ref an update would take, as the last check left it, with no network: the
    release the check fetched (STABLE) for a copy on releases, else the app's master. ""
    when a copy on releases has none fetched here: nothing can be said to wait."""
    if channel() == "master":
        return MASTER
    have = git("rev-parse", "-q", "--verify", f"refs/remotes/{STABLE}", check=False)
    return STABLE if have.returncode == 0 else ""


def _shallow() -> bool:
    return git("rev-parse", "--is-shallow-repository").stdout.strip() == "true"


def merge_base() -> str | None:
    """The last app commit this repo merged, or None if it never has.

    A cloud session's clone is shallow, and the last sync can sit below its
    depth, which looks exactly like never having synced. Treating that as a
    first sync would re-merge the whole app as unrelated history, so the clone
    is deepened until the base turns up or the history runs out.
    """
    for _ in range(6):
        r = git("merge-base", "HEAD", APP, check=False)
        if r.returncode == 0:
            return r.stdout.strip()
        if not _shallow():
            return None
        git("fetch", "--quiet", "--deepen=500", "origin", check=False)
    if _shallow():
        git("fetch", "--quiet", "--unshallow", "origin", check=False)
    r = git("merge-base", "HEAD", APP, check=False)
    return r.stdout.strip() if r.returncode == 0 else None


def installed() -> str | None:
    """The newest app commit this repo holds, or None if it never synced: the version its
    app-owned files should match. On releases that is usually the release it took, but a
    first sync takes master, which is newer than the release before it: measured against
    that release, every file changed since read as edited here, and the next sync put the
    person back to the older release and called it their edit (2026-10-25)."""
    base = merge_base()              # deepens a shallow clone until the last sync turns up
    if base is None:
        return None
    r = git("merge-base", "HEAD", MASTER, check=False)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else base


def _tree(ref: str) -> dict[str, tuple[str, str]]:
    """path -> (mode, blob) for every file at ref."""
    out = {}
    for line in git("ls-tree", "-r", "--full-tree", ref).stdout.splitlines():
        meta, path = line.split("\t", 1)
        mode, _, sha = meta.split()
        out[path] = (mode, sha)
    return out


def _index() -> dict[str, tuple[str, str]]:
    """path -> (mode, blob) for every file in the index (a merge in progress included)."""
    out = {}
    for line in git("ls-files", "-s").stdout.splitlines():
        meta, path = line.split("\t", 1)
        mode, sha, _ = meta.split()
        out[path] = (mode, sha)
    return out


def drift(ref: str = "HEAD", app: str | None = None) -> tuple[list[str], list[str]]:
    """App-owned files at ref that differ from the app's at `app` (APP by default), and
    ones the app lacks."""
    mine = {p: v for p, v in _tree(ref).items() if not is_personal(p)}
    theirs = _tree(app or APP)
    changed = sorted(p for p, v in theirs.items() if mine.get(p) != v and not is_personal(p))
    extra = sorted(p for p in mine if p not in theirs)
    return changed, extra


def _dirty() -> list[str]:
    return git("status", "--porcelain", "--untracked-files=no").stdout.splitlines()


SAVED_FIRST = "Saved before the day's update"

# Where a file of the person's goes that stood in the update's way: an unsaved edit to one of
# the app's own files, which the update puts back anyway, or a file not saved yet under a name
# the update brings. One folder at the top of the copy, holding a rule of its own that nothing
# in it is ever saved, so it is never taken for the app's code or the person's files, and never
# cleared: what is kept here is theirs to look at or throw away.
KEPT_DIR = ".set-aside"


def _keep_aside(paths: list[str]) -> list[tuple[str, str]]:
    """A copy of each file in KEPT_DIR, at its own path with ".mine" on the end (".2.mine" and
    on where one is there already, so nothing kept before is written over). [(path, where it
    was kept)], for the files there were to keep; None where one could not be kept."""
    base = os.path.join(ROOT, KEPT_DIR)
    import shutil
    try:
        os.makedirs(base, exist_ok=True)
        rule = os.path.join(base, ".gitignore")
        if not os.path.exists(rule):
            with open(rule, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("# Kept by tools/sync_app.py: never saved.\n*\n")
        out = []
        for p in paths:
            src = os.path.join(ROOT, p)
            if not os.path.lexists(src) or os.path.isdir(src):
                continue
            rel, n = f"{KEPT_DIR}/{p}.mine", 2
            while os.path.lexists(os.path.join(ROOT, rel)):
                rel, n = f"{KEPT_DIR}/{p}.{n}.mine", n + 1
            dst = os.path.join(ROOT, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst, follow_symlinks=False)
            out.append((p, rel))
        return out
    except OSError:
        return None


def _say_kept(kept: list[tuple[str, str]], why: str) -> None:
    print(f"sync_app: {why} Each was kept in {KEPT_DIR}/ first, so nothing of it is lost:")
    for p, rel in kept[:30]:
        print(f"  {p}: kept as {rel}")
    if len(kept) > 30:
        print(f"  ... and {len(kept) - 30} more, in {KEPT_DIR}/")


def _dirty_paths(line: str) -> list[str]:
    """The path, or both paths of a move, that one line of `git status --porcelain` names."""
    return [p.strip().strip('"') for p in line[3:].split(" -> ") if p.strip()]


def _put_app_files_back(paths: list[str]) -> bool:
    """Unsaved edits to the app's own files, kept aside and the files put back as they are
    saved here; a file the app's history does not hold is taken out once kept. The update
    puts the app's version back in any case, so only the edit could be lost, and it is kept.
    False where anything could not be done."""
    kept = _keep_aside(paths)
    if kept is None:
        return False
    held = set(git("ls-tree", "-r", "--name-only", "--full-tree", "HEAD", "--", *paths,
                   check=False).stdout.splitlines())
    back = [p for p in paths if p in held]
    out = [p for p in paths if p not in held]
    if back and git("checkout", "HEAD", "--", *back, check=False).returncode:
        return False
    if out:
        git("rm", "-q", "--cached", "--ignore-unmatch", "--", *out, check=False)
        for p in out:
            try:
                os.remove(os.path.join(ROOT, p))
            except OSError:
                pass
    if kept:
        _say_kept(kept, "the update puts the app's own files back, and a change made here to "
                        f"{len(kept)} of them was not saved yet.")
    return True


def _unsaved(update: bool = False) -> list[str]:
    """What still stops the update once what can be moved out of its way has been.

    `update`: this run takes the app's update. An unsaved edit to one of the app's own files
    is then kept aside (KEPT_DIR), the file put back, and the update carries on, since the
    update puts that file back in any case. On a computer it stopped every day's check for
    good, since nothing there saves it (the review of 2026-11-18). Taking master alone, which
    puts no app file back, still stops on it.

    The person's own files left unsaved in a cloud chat are saved. One unsaved file of theirs
    (a chat that never landed its work) stopped every morning's update and every retry after
    it, and the copy stayed on an old version for days (the chat-only review, 2026-11-03).
    Saving their files is always yes (CLAUDE.md, "Saving"), so it is done here, in one commit
    of those files alone, and the turn's landing takes it to master. Only in a cloud chat,
    where each chat has a computer of its own and what is unsaved is its own; on a computer
    another chat may be writing them, so they stop the update there, before anything is
    moved. Nothing is done mid-merge."""
    dirty = _dirty()
    if not dirty or any(ln[:2] in ("UU", "AA", "DD", "AU", "UA", "DU", "UD") for ln in dirty) \
            or git("rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).returncode == 0:
        return dirty
    paths = [p for ln in dirty for p in _dirty_paths(ln)]
    if not paths:
        return dirty
    mine = [p for p in paths if is_personal(p)]
    apps = [p for p in paths if not is_personal(p)]
    if mine and not CLOUD:
        return dirty
    if apps and not update:
        return dirty
    if apps and not _put_app_files_back(apps):
        return _dirty()
    if mine:
        if git("commit", "-q", "-m", SAVED_FIRST, "--", *mine, check=False).returncode != 0:
            return _dirty()
        print(f"sync_app: saved {len(mine)} of the person's own changed file(s) first, in a "
              "commit of their own; nothing in them changed.")
    return _dirty()


def _app_commit(sha: str) -> bool:
    """Is `sha` one of the app's own commits, as fetched here (its master or the release)?"""
    for ref in (MASTER, STABLE, f"{REMOTE}/release-tag"):
        have = git("rev-parse", "-q", "--verify", f"refs/remotes/{ref}^{{commit}}", check=False)
        if have.returncode == 0 and git("merge-base", "--is-ancestor", sha, have.stdout.strip(),
                                        check=False).returncode == 0:
            return True
    return False


def _undo_stopped_update() -> bool:
    """An update's own merge left half made (the chat closed, the computer slept or the check
    was stopped mid-merge) is undone, so the update is taken again whole. Left as it was, every
    later check stopped on it for good, naming every file the update brings, and a chat told to
    commit them would save a half-made update (the update audit, 2026-12-20). Only a merge of
    an app commit; a merge of anything else is left for whoever started it. A change of the
    person's made since, to a file the merge holds, is kept aside first. Run under the
    landing's lock, so it never undoes a merge another check is making. True when undone."""
    merging = git("rev-parse", "-q", "--verify", "MERGE_HEAD", check=False)
    if merging.returncode or not _app_commit(merging.stdout.strip()):
        return False
    edited = [p for p in git("diff", "--name-only").stdout.splitlines()
              if p and not is_personal(p)]
    kept = _keep_aside(edited) if edited else []
    if kept is None:
        return False
    # Kept, so put back as the merge left them: git will not undo a merge over a change made
    # since to a file it holds.
    if edited and git("checkout", "--", *edited, check=False).returncode:
        return False
    if git("merge", "--abort", check=False).returncode:
        return False
    print("sync_app: an update stopped halfway last time was undone, so it is taken again "
          "whole now.")
    if kept:
        _say_kept(kept, f"{len(kept)} file(s) the stopped update was bringing had been "
                        "changed since.")
    return True


def _abort(why: str, paths: list[str]) -> int:
    git("merge", "--abort", check=False)
    print(f"sync_app: stopped, nothing changed. {why}")
    for p in paths[:30]:
        print(f"  {p}")
    if len(paths) > 30:
        print(f"  ... and {len(paths) - 30} more")
    return 1


def _named(r: subprocess.CompletedProcess) -> list[str]:
    """The files git named, one a line after a tab, in why it would not start the merge."""
    said = (r.stderr or "") + "\n" + (r.stdout or "")
    return [ln.strip() for ln in said.splitlines() if ln.startswith("\t") and ln.strip()]


def _out_of_the_way(r: subprocess.CompletedProcess) -> bool:
    """Git would not start the merge because files here not saved yet sit where the update
    brings files of the same names: each is kept aside (KEPT_DIR) and taken out of the way,
    so the update can come in. On a computer nothing ever saves or moves such a file, and the
    update stopped on it every day for good (the review of 2026-11-18). Only when every file
    git named is one of the app's paths, on disk and not saved here; True when they were."""
    paths = _named(r)
    if not paths or any(is_personal(p) for p in paths):
        return False
    held = set(git("ls-files", "--", *paths, check=False).stdout.splitlines())
    if held or not all(os.path.isfile(os.path.join(ROOT, p)) for p in paths):
        return False
    kept = _keep_aside(paths)
    if not kept or len(kept) != len(paths):
        return False
    for p in paths:
        try:
            os.remove(os.path.join(ROOT, p))
        except OSError:
            return False
    _say_kept(kept, f"{len(kept)} file(s) here, not saved yet, had the name of a file the "
                    "update brings, and the app's own file takes that name.")
    return True


def _refused(r: subprocess.CompletedProcess) -> int:
    """Git would not start the merge at all (no MERGE_HEAD): most often a file here that is
    not saved yet sits where the update brings one. Carrying on put the app's file over
    theirs and committed a plain commit that recorded no merge (2026-10-25). Nothing has
    changed at this point, so the stop names their files and git's own reason."""
    paths = _named(r)
    if paths:
        print("sync_app: stopped, nothing changed. These files here are not saved yet, and "
              "the update brings a file of the same name: rename them or move them out of "
              "this folder (the app's own file takes that name), then run this again:")
        for p in paths[:30]:
            print(f"  {p}")
        return 1
    print(f"sync_app: stopped, nothing changed. Git would not take the update: {_git_error(r)}")
    return 1


def _changelog(old: str) -> list[str]:
    diff = git("diff", old, "HEAD", "--", "CHANGELOG.md", check=False).stdout
    return [ln[1:] for ln in diff.splitlines()
            if ln.startswith("+") and not ln.startswith("+++") and ln[1:].strip()]


def headlines(lines: list[str], maintainer: bool = True) -> list[str]:
    """One line per new CHANGELOG entry, its bold headline, so a sync that brings a whole
    release names every change rather than the first entry's opening lines. Lines that
    start no entry (a heading, a reworded line inside an old entry) are left out; with no
    entry at all, the lines themselves. A headline that runs onto the next line is read
    whole: one printed as "**A contact who shares a first name with the app's" (2026-10-22).

    For anyone but the maintainer, an entry about the maintainer's own tools, or one headed
    by a tool's name, is left out: the chat passes these lines on, and a person was told
    about pull requests and a `--probe` option (2026-10-22)."""
    entries: list[str] = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("- "):
            entries.append(s)
        elif entries and ln[:1].isspace() and s and not s.startswith(("#", "- ")):
            entries[-1] += " " + s
    out = []
    for e in entries:
        m = re.match(r"- \*\*(.+?)\*\*", e)
        head = " ".join((m.group(1) if m else e[2:]).split()).strip()
        if not maintainer and (head.startswith("`") or "maintainer" in e[:240].lower()):
            continue
        out.append(head)
    return out if entries else lines


def _stop_dirty(dirty: list[str]) -> int:
    print("sync_app: stopped, nothing changed. Commit or stash these first:")
    for ln in dirty[:20]:
        print(f"  {ln}")
    if not CLOUD:
        print("  If another chat works in this folder, these are its files: never commit or "
              "discard them from here. Give this chat a folder of its own instead: "
              "python3 tools/sync_app.py --worktree <a short name for this chat>")
    return 1


# A landing in progress in this copy (tools/land.py, its lock in the git folder) merges master
# itself and tests the tree it pushes. app_setup.take_master steps aside from it; the day's
# check merged master and the app's update under it, from every wake's --if-stale, so the
# landing tested one tree and pushed another, or two merges fought over git's index (the
# engine review, 2026-11-11). Each merge here now holds the landing's own lock the same way.
SAVE_RUNNING = ("sync_app: a save is running in this copy, so nothing was brought in now; the "
                "next check brings it in.")
_STEPPED_ASIDE: list = []


def _apart_from_a_landing(step):
    """`step()` under the landing's lock (land._holding), as take_master runs its merge: while
    another landing holds it, nothing is merged, SAVE_RUNNING is said, and the day's check is
    left to run again (`_STEPPED_ASIDE`)."""
    try:
        import land
        held = land._holding(ROOT)
        mine = held.__enter__()
    except Exception:  # noqa: BLE001  an older or half-made copy with no landing: as before
        held, mine = None, True
    try:
        if not mine:
            if not _STEPPED_ASIDE:
                print(SAVE_RUNNING)
            _STEPPED_ASIDE.append(True)
            return 0
        return step()
    finally:
        if held is not None:
            held.__exit__(None, None, None)


def sync() -> int:
    """The update: the app's waiting commits merged in. Every run takes it by default; where
    the person's profile says updates wait for their word, only --update does. Never while a
    landing runs in this copy (_apart_from_a_landing)."""
    return _apart_from_a_landing(_sync)


def _sync() -> int:
    _undo_stopped_update()
    dirty = _unsaved(update=True)
    if dirty:
        return _stop_dirty(dirty)
    base = merge_base()
    old = git("rev-parse", "HEAD").stdout.strip()
    behind = git("merge-base", "--is-ancestor", APP, "HEAD", check=False).returncode != 0
    if behind:
        incoming = (git("diff", "--name-only", "--no-renames", base, APP).stdout.split()
                    if base else git("ls-tree", "-r", "--name-only", "--full-tree", APP).stdout.split())
        bad = [p for p in incoming if is_personal(p)]
        if bad:
            print("sync_app: stopped, nothing changed. The app's commits touch personal paths, "
                  "which the app must never carry:")
            for p in bad[:30]:
                print(f"  {p}")
            return 1
        args = ["merge", "--no-ff", "--no-commit"]
        if base is None:
            args.append("--allow-unrelated-histories")
        r = git(*args, APP, check=False)
        if r.returncode and git("rev-parse", "-q", "--verify", "MERGE_HEAD",
                                check=False).returncode and _out_of_the_way(r):
            r = git(*args, APP, check=False)
        if r.returncode and git("rev-parse", "-q", "--verify", "MERGE_HEAD",
                                check=False).returncode:
            return _refused(r)
        conflicted = git("diff", "--name-only", "--diff-filter=U").stdout.split()
        if any(is_personal(p) for p in conflicted):
            return _abort("A personal path conflicted:", [p for p in conflicted if is_personal(p)])
        theirs = _tree(APP)
        for p in conflicted:
            if p in theirs:
                git("checkout", APP, "--", p)
            else:
                git("rm", "-q", "--", p)
    # Drift: app-owned files that still differ from the app's, after the merge or
    # with nothing to merge, deleted ones included. Put back to the app's version: the one
    # just merged, or with nothing to merge the one this repo already holds, never an older
    # release than that.
    ref = APP if behind else (installed() or APP)
    index = _index()
    restored = [p for p, v in _tree(ref).items()
                if not is_personal(p) and index.get(p) != v]
    for i in range(0, len(restored), 100):
        git("checkout", ref, "--", *restored[i:i + 100])
    if any(is_personal(p) for p in git("diff", "--cached", "--name-only").stdout.split()):
        return _abort("A personal path would change.", [
            p for p in git("diff", "--cached", "--name-only").stdout.split() if is_personal(p)])
    if not behind and not restored:
        _, extra = drift(app=ref)
        print("sync_app: up to date with the app.")
        if extra:
            print(f"  {len(extra)} app-owned file(s) here that the app does not have (kept): "
                  + ", ".join(extra[:5]) + (" ..." if len(extra) > 5 else ""))
        return 0
    n = int(git("rev-list", "--count", f"{old}..{APP}").stdout.strip() or 0) if behind else 0
    title = (f"{SYNC_SUBJECT}: {n} new commit(s)" if behind
             else f"{SYNC_SUBJECT}: {len(restored)} app-owned file(s) put back")
    body = ""
    if restored:
        body = ("App-owned files edited here, put back to the app's version:\n"
                + "\n".join(f"- {p}" for p in restored))
    cmd = ["commit", "-q", "-m", title] + (["-m", body] if body else [])
    r = git(*cmd, check=False)
    if r.returncode != 0:
        return _abort("The commit failed: " + (r.stderr.strip() or r.stdout.strip()), [])
    print(f"sync_app: {title.split(': ', 1)[1]}.")
    mine = maintainers()
    if behind and mine:
        print(git("diff", "--stat", "--stat-width=100", old, "HEAD").stdout.rstrip())
    for p in restored:
        print(f"  put back (edited here): {p}")
    # Nothing to tell someone who has not set up yet: their first sync's CHANGELOG is every
    # change the app ever made, twenty headlines about things they never used.
    new = (headlines(_changelog(old), maintainer=mine)
           if os.path.isdir(os.path.join(ROOT, "profile")) else [])
    if new and not _STARTER[0]:      # the starter tells the person nothing (#282)
        print("What changed (for the person, in one plain line):")
        for ln in new[:20]:
            print(f"  - {ln}")
        if len(new) > 20:
            print(f"  ... and {len(new) - 20} more (CHANGELOG.md)")
    # Commands and skills are read from disk each time they run; these are read once, when
    # a chat starts, so a chat kept open for days would go on following the old copy.
    for p in ("CLAUDE.md", "AGENTS.md"):
        if git("diff", "--quiet", old, "HEAD", "--", p, check=False).returncode:
            print(f"Claude: {p} changed. A chat that was already open is still following the "
                  f"copy it read when it started: read {p} again now, before going on.")
    return 0


STAMP = "ljs-last-sync"


def _git_dirs(root: str) -> tuple[str, str] | None:
    """(this checkout's own git folder, the folder every worktree of the repo shares), both
    absolute; the same folder in the repo's main checkout. None outside git."""
    r = run_git(root, "rev-parse", "--absolute-git-dir", "--git-common-dir")
    got = r.stdout.split("\n")
    if r.returncode or len(got) < 2 or not got[0].strip() or not got[1].strip():
        return None
    own, common = got[0].strip(), got[1].strip()
    return own, common if os.path.isabs(common) else os.path.normpath(os.path.join(root, common))


def _stamp_path(root: str | None = None) -> str | None:
    """Where this checkout keeps the day's check: its own git folder. Each worktree, a second
    chat on the same computer in a folder of its own, keeps its own record: one shared by all
    of them told a chat that had taken an update it was older than another chat's sync of
    the same update, and its own --if-stale that another chat's check was its own
    (2026-10-21). In the main checkout this is the folder every worktree shares, as before."""
    dirs = _git_dirs(root or ROOT)
    return os.path.join(dirs[0], STAMP) if dirs else None


def _stamp_line() -> str:
    p = _stamp_path()
    try:
        with open(p, encoding="utf-8") as fh:
            return fh.read().strip()
    except (OSError, TypeError):
        return ""


def last_checked() -> str:
    """The date (YYYY-MM-DD) of the last successful sync in this checkout, or "" if none."""
    got = _stamp_line().split()
    return got[0] if got else ""


def _day_line(now: datetime.datetime | None = None) -> str:
    """The day's check as written: the date, and the UTC offset of the clock it was read
    from ("2026-10-26 +1100"). In a cloud chat person.py sets the person's own zone, so
    profile_upgrades.py writes their date while sync_app's own process reads the cloud
    computer's UTC one; stamped with its offset, the day is read back by the clock that
    wrote it, whichever process asks (2026-10-25)."""
    now = now or datetime.datetime.now().astimezone()
    return now.strftime("%Y-%m-%d %z").strip()


def _stale_day(line: str, now: datetime.datetime | None = None) -> bool:
    """Is the day in `line` (as _day_line writes it) earlier than today, by the clock it was
    written in? A date with no offset (an older copy wrote it) is read in this computer's
    own day."""
    got = line.split()
    if not got:
        return True
    now = now or datetime.datetime.now().astimezone()
    m = re.fullmatch(r"([+-])(\d\d)(\d\d)", got[1]) if len(got) > 1 else None
    if m:
        off = datetime.timedelta(hours=int(m.group(2)), minutes=int(m.group(3)))
        today = now.astimezone(datetime.timezone(-off if m.group(1) == "-" else off)).date()
    else:
        today = now.astimezone().date() if now.tzinfo else now.date()
    return got[0] < today.isoformat()


def _record_check(root: str | None = None) -> None:
    """The day's check, recorded in the repo the sync ran in. Never in the app itself, which
    takes no updates: there the record only came from its own tests, written into the git
    folder every worktree shares, and told the other worktrees they were behind."""
    root = root or ROOT
    if is_the_app(root):
        return
    p = _stamp_path(root)
    if p:
        try:
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(_day_line() + "\n")
            # The commit the sync left this checkout on, and the app commit it took: an
            # /upgrade worktree made from an older commit lists the wrong upgrades, and
            # `behind_sync()` says so instead.
            def g(*args):
                return run_git(root, *args).stdout.strip()
            head = g("rev-parse", "HEAD")
            app = g("rev-parse", "--verify", "-q", APP + "^{commit}")
            if app and run_git(root, "merge-base", "--is-ancestor", app, "HEAD").returncode:
                app = ""
            if head:
                with open(p + "-head", "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(head + "\n" + (app + "\n" if app else ""))
        except OSError:
            pass


def plain_state_endings(root: str | None = None) -> str:
    """Give the state files plain line endings once, in a commit of their own that changes no
    row, wherever .gitattributes asks for them and the committed copy still has CRLF. Without
    it the rule made every committed CRLF state file read as changed in a fresh checkout, and
    the next sync, which pulls master only into a clean folder, stopped (found by
    tools/rehearse_sync.py on a real repo, 2026-10-21). Returns the line to say, or ""."""
    root = root or ROOT

    def g(*args):
        return run_git(root, *args)
    paths = [ln.split(":")[0] for ln in g("check-attr", "eol", "--", *_STATE_FILES)
             .stdout.splitlines() if ln.rstrip().endswith(": eol: lf")]
    if not paths:
        return ""
    eol = g("ls-files", "--eol", "--", *paths).stdout.splitlines()
    need = [ln.split("\t", 1)[1] for ln in eol if "\t" in ln
            and ln.split()[0] in ("i/crlf", "i/mixed")]
    if not need or g("diff", "--quiet", "--", *need).returncode not in (0, 1):
        return ""
    # Their own uncommitted edits to these files stay theirs: never folded into this commit.
    if g("diff", "--quiet", "HEAD", "--", *need).returncode == 1 and \
            g("diff", "--quiet", "--ignore-cr-at-eol", "HEAD", "--", *need).returncode == 1:
        return ""
    g("add", "--renormalize", "--", *need)
    r = g("commit", "-q", "-m", "State files: plain line endings (no row changed)",
          "--", *need)
    if r.returncode:
        return ""
    return ("state files: %s given plain line endings, no row changed, so a chat that saves "
            "them with another program no longer changes every line" % ", ".join(need))


def lf_checkout(root: str | None = None) -> int:
    """Rewrite, from the repo, every file this checkout still holds with CRLF where the repo
    now asks for LF and the file has no change of its own. A Windows checkout made before
    .gitattributes said `* text=auto eol=lf` keeps CRLF in every file the update did not
    touch, and a CRLF shell script stops at its first line in bash; git calls them unchanged,
    so nothing else ever rewrites them. Returns how many it rewrote. Never raises."""
    root = root or ROOT
    try:
        out = run_git(root, "ls-files", "--eol", "-z").stdout
        need = []
        for rec in out.split("\0"):
            meta, _, path = rec.partition("\t")
            f = meta.split()
            if path and len(f) >= 3 and f[0] == "i/lf" and f[1] in ("w/crlf", "w/mixed") \
                    and "eol=lf" in meta:
                need.append(path)
        done = 0
        for i in range(0, len(need), 100):
            part = need[i:i + 100]
            if run_git(root, "diff", "--quiet", "--", *part).returncode:
                part = [p for p in part if not run_git(root, "diff", "--quiet", "--",
                                                       p).returncode]
            # Removed, then checked out: git skips writing a file it counts as up to date,
            # and these all are (checkout-index -f too, tried 2026-10-25).
            for path in part:
                try:
                    os.remove(os.path.join(root, path))
                except OSError:
                    pass
            if part and not run_git(root, "checkout", "--", *part).returncode:
                done += len(part)
        return done
    except Exception:  # noqa: BLE001  a tidy-up must never stop the sync it follows
        return 0


# The state files .gitattributes keeps with plain line endings.
_STATE_FILES = ("job_search_tracker.csv", "network_contacts.csv", "network_threads.csv",
                "job_scraper/seen_jobs.json", "documents/interview/question_bank.csv")


def _sync_records(root: str) -> list[tuple[float, str, str]]:
    """[(when, head, app commit)] for every sync recorded in this repo: this checkout's own
    when it has one, else every worktree's (a worktree made for /upgrade has none of its
    own), newest first."""
    own = _stamp_path(root)
    paths = [own + "-head"] if own and os.path.exists(own + "-head") else []
    if not paths:
        import glob
        dirs = _git_dirs(root)
        if dirs:
            paths = [os.path.join(dirs[1], STAMP + "-head")] + glob.glob(
                os.path.join(glob.escape(dirs[1]), "worktrees", "*", STAMP + "-head"))
    out = []
    for path in paths:
        try:
            with open(path, encoding="utf-8") as fh:
                got = fh.read().split()
            out.append((os.path.getmtime(path), got[0] if got else "",
                        got[1] if len(got) > 1 else ""))
        except OSError:
            continue
    return sorted((r for r in out if r[1]), reverse=True)


def behind_sync(root: str | None = None) -> str:
    """A plain line when this checkout is older than the last sync in this repo (a worktree
    made from a commit before it), else "". A checkout that took the same app commit in a
    sync of its own is not older. Never in the app itself. Never raises."""
    root = root or ROOT

    def g(*args):
        return run_git(root, *args)
    try:
        if is_the_app(root):
            return ""
        known = [(h, a) for _t, h, a in _sync_records(root)
                 if not g("cat-file", "-e", h + "^{commit}").returncode]
    except (OSError, TypeError):
        return ""
    if not known:
        return ""
    for head, app in known:
        if g("merge-base", "--is-ancestor", head, "HEAD").returncode != 1:
            return ""
        if app and not g("cat-file", "-e", app + "^{commit}").returncode and \
                g("merge-base", "--is-ancestor", app, "HEAD").returncode == 0:
            return ""
    return ("This checkout is older than the last update of this repo, so it would list the "
            "wrong changes. Update it first: git merge %s, then run this again." % known[0][0][:12])


# What the app's one hook (tools/learned.py) says beside the day's first message in any chat
# while today's check has not run.
HOOK_LINE = ("The app's daily update check has not run in this copy today. Before anything "
             "else in this turn, run python3 tools/sync_app.py --if-stale --on \"<this chat's "
             "model>\" and do what it prints (its page steps at once, never asked), then carry "
             "on with the message. Say nothing about it unless it printed a line for the person.")


def stale() -> bool:
    """True in a person's repo whose check has not run today. Never raises."""
    try:
        return not is_the_app() and _stale_day(_stamp_line())
    except Exception:  # a reminder must never break the tool that asked for it
        return False


# A new chat's one look (app.py start, on a day already checked): the maintainer started new
# chats on the app's master and found them a version behind until the next day (2026-11-11).
# One round trip, nothing fetched; a chat already open keeps the once-a-day rule.
LOOK_TIMEOUT = 20


def moved() -> bool:
    """Has what this copy follows (the app's master, or its newest release on stable) moved
    past the last app commit merged here? Where updates wait for the person's word, a version
    the last look already saw is no news. False in the app itself and on any failure: the
    day's rule stands. Never raises."""
    try:
        if is_the_app():
            return False
        r = run_git(ROOT, "ls-remote", app_url(), f"refs/heads/{BRANCH}", "refs/tags/v*",
                    timeout=float(os.environ.get("LJS_NET_TIMEOUT") or LOOK_TIMEOUT))
        if r.returncode:
            return False
        refs = {}
        for line in r.stdout.splitlines():
            sha, _, name = line.partition("\t")
            if name.endswith("^{}"):
                refs[name[:-3]] = sha.strip()            # the commit an annotated tag names
            else:
                refs.setdefault(name.strip(), sha.strip())
        target, seen = refs.get(f"refs/heads/{BRANCH}", ""), MASTER
        if channel() != "master":
            tags = []
            for n in refs:
                m = RELEASE.match(n[len("refs/tags/"):]) if n.startswith("refs/tags/") else None
                if m:
                    tags.append((tuple(int(x) for x in m.groups()), n))
            if tags:
                target, seen = refs[max(tags)[1]], STABLE
        if not target:
            return False
        if run_git(ROOT, "merge-base", "--is-ancestor", target, "HEAD").returncode == 0:
            return False
        if updates() == "when_asked":
            got = run_git(ROOT, "rev-parse", "-q", "--verify", f"refs/remotes/{seen}^{{commit}}")
            if got.stdout.strip() == target:
                return False
        return True
    except Exception:  # noqa: BLE001  a look must never stop the start
        return False


# ------------------------------------------------------------ an update waiting
#
# For a repo whose person asked to choose when the app updates (`updates()` is
# "when_asked"): a plain run looks at the app and changes nothing; when a newer version is
# waiting it says so to the person in one line, once for that version, and `--update`
# takes it when they ask.
#
# What was said is kept in the git folder every worktree of this clone shares, never in a
# tracked file: it records what this computer's chats have told the person, and a tracked
# record would be a commit on every check that every chat then merges. A new cloud chat is
# a new clone, so it says a waiting version once more; the brief leaves the line out when
# its last message already said it (automation/prompts/_common.md).

SAID = "ljs-update-said"


def _said_path(root: str | None = None) -> str | None:
    dirs = _git_dirs(root or ROOT)
    return os.path.join(dirs[1], SAID) if dirs else None


def waiting(ref: str | None = None) -> str:
    """The app commit an update would bring in (from APP, or `ref`), or "" when this repo
    already holds it."""
    ref = ref or APP
    if git("merge-base", "--is-ancestor", ref, "HEAD", check=False).returncode == 0:
        return ""
    return git("rev-parse", "--verify", "-q", ref + "^{commit}", check=False).stdout.strip()


def brings(base: str | None, maintainer: bool, ref: str | None = None) -> str:
    """What the waiting update brings, in plain words: its first change, and how many more.
    Read from the CHANGELOG entries it adds, as an update's own "What changed" lines are."""
    # Never synced: the copy was made from the app, so its own CHANGELOG is where it starts.
    diff = git("diff", base or "HEAD", ref or APP, "--", "CHANGELOG.md", check=False).stdout
    lines = [ln[1:] for ln in diff.splitlines()
             if ln.startswith("+") and not ln.startswith("+++") and ln[1:].strip()]
    heads = (headlines(lines, maintainer=maintainer)
             if any(ln.strip().startswith("- ") for ln in lines) else [])
    if not heads:
        return "small fixes and improvements"
    first = heads[0].rstrip(" .;:,")
    if len(first) > 140:
        first = first[:140].rsplit(" ", 1)[0].rstrip(" .;:,") + "..."
    more = len(heads) - 1
    return first + (f", and {more} more change{'' if more == 1 else 's'}" if more else "")


def waiting_line(base: str | None, maintainer: bool, ref: str | None = None) -> str:
    """The one line the person hears about a waiting update."""
    return f'An update is waiting: {brings(base, maintainer, ref)}. Say "update" when you want it.'


def say_waiting(sha: str, line: str, root: str | None = None) -> bool:
    """Print the line for the waiting version `sha`, unless this clone has said it already.
    True when it was printed. Never raises."""
    p = _said_path(root)
    try:
        with open(p, encoding="utf-8") as fh:
            if fh.read().split()[:1] == [sha]:
                return False
    except (OSError, TypeError, IndexError):
        pass
    print("Update waiting. Claude: tell the person this once, at the end of your reply, in "
          "these words; the app updates only when they say so:")
    print(f"  {line}")
    try:
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(sha + "\n")
    except (OSError, TypeError):
        pass
    return True


def look() -> int:
    """A plain run and --if-stale where updates wait for the person's word: the app looked
    at and nothing of it taken. When a newer version is waiting, one line for the person,
    once for that version."""
    _apart_from_a_landing(lambda: (_undo_stopped_update(), 0)[1])
    dirty = _unsaved()
    if dirty:
        return _stop_dirty(dirty)   # the day's upkeep below commits; never over their work
    rc = check()
    sha = waiting()
    if sha:
        print(f"sync_app: the update waiting is {TAG or sha[:12]}; none of it was taken.")
    if sha and os.path.isdir(os.path.join(ROOT, "profile")):
        # Nothing for someone not set up yet: setting up takes the first update.
        if not _STARTER[0]:          # the starter tells the person nothing (#282)
            say_waiting(sha, waiting_line(installed(), maintainers()))
    return rc


def nudge() -> None:
    """One line on stderr when today's check has not run; for the tools a day's work starts
    with. Nothing where updates wait for the person's word: their look says what is waiting,
    once, and a reminder to run it mid-task is not theirs to want."""
    if stale() and updates() == "auto":
        print("note: the app has not been checked for updates today. Run "
              "`python3 tools/sync_app.py --if-stale --on \"<this session's model>\"` first, then "
              "this again.", file=sys.stderr)


def rewritten(old: str, new: str) -> bool:
    """Did origin/master move to a commit that does not contain where it was: a history
    rewrite, which git fetch prints as "(forced update)"?"""
    return bool(old and new and old != new) and git(
        "merge-base", "--is-ancestor", old, new, check=False).returncode != 0


def _own_commits(old: str) -> list[str]:
    """The commits on this branch that are the person's own work, oldest first: not on the
    old master or the new one, no merge (a sync's merge, or master's), and none of the app's
    commits a sync brought in, whether or not this clone still has the app's refs. Listing
    those too gave a `git cherry-pick` that stopped on the merge and carried nothing
    (2026-10-25); the next sync brings the app's commits again anyway."""
    app_side = []
    merges = git("rev-list", "--merges", "HEAD", "--not", old, "origin/master",
                 check=False).stdout.split()
    for m in merges:
        subject = git("log", "-1", "--format=%s", m, check=False).stdout.strip()
        if subject.startswith(SYNC_SUBJECT):
            app_side += git("rev-parse", f"{m}^@", check=False).stdout.split()[1:]
    return git("rev-list", "--reverse", "--no-merges", "HEAD", "--not", old, "origin/master",
               f"--remotes={REMOTE}", *app_side, check=False).stdout.split()


def after_rewrite(old: str) -> int:
    """origin/master was rewritten. Merging it into a checkout made before conflicts on
    hundreds of files, and a person had to warn the session in their own prompt. A branch
    holding nothing beyond the old master moves to the new one; a branch with commits of its
    own is left alone, with those commits named and the way to carry them across."""
    branch = git("rev-parse", "--abbrev-ref", "HEAD", check=False).stdout.strip()
    mine = _own_commits(old)
    if not mine:
        moved = (git("checkout", "-q", "-B", branch, "origin/master", check=False)
                 if branch and branch != "HEAD"
                 else git("checkout", "-q", "--detach", "origin/master", check=False))
        if moved.returncode:
            # Never "nothing was lost" when nothing moved: files in the way stop the checkout.
            in_way = [ln.strip() for ln in moved.stderr.splitlines() if ln.startswith(("\t", "  "))]
            return _abort("master's history was rewritten (a forced update), and moving this "
                          "branch onto the new master was refused: these files are in the way. "
                          "Commit or move them, then run the sync again:", in_way or
                          [moved.stderr.strip()[:300]])
        print("sync_app: master's history was rewritten (a forced update). This branch held "
              "nothing of its own, so it now starts from the new master; nothing was lost.")
        return 0
    print(f"sync_app: stopped, nothing changed. master's history was rewritten (a forced update), "
          f"and this branch has {len(mine)} commit(s) of its own. Do not merge: carry them onto "
          "the new master instead, then sync again:")
    print(f"  git switch -c {branch or 'work'}-rebased origin/master && git cherry-pick "
          + " ".join(c[:12] for c in mine))
    return 1


def abandoned(before: str, now: str) -> str:
    """A commit this checkout is built on that origin/master no longer contains, or "".

    That is what a history rewrite leaves behind, however it was fetched: by this sync, or
    by hand before it, and then perhaps fast-forwarded again. Every value origin/master has
    held is in its reflog; one this branch contains and the new master does not is the old
    history. A branch already on the new master contains none of them."""
    # The reflog file itself: each line holds the value before and after one update, and
    # the value before the first update (the one a fresh clone started from) is in no
    # entry `git reflog` prints.
    log = git("rev-parse", "--git-path", "logs/refs/remotes/origin/master",
              check=False).stdout.strip()
    try:
        with open(log if os.path.isabs(log) else os.path.join(ROOT, log), encoding="utf-8",
                  errors="replace") as fh:
            values = [h for line in fh.readlines()[-200:] for h in line.split()[:2]]
    except OSError:
        values = []
    seen = [before] + values[::-1]
    for old in dict.fromkeys(h for h in seen if h and h != now):
        if rewritten(old, now) and git("merge-base", "--is-ancestor", old, "HEAD",
                                       check=False).returncode == 0:
            return old
    return ""


def _driver() -> None:
    """The row-by-row merge for the state files, set before anything is merged. Config is
    not committed, so a fresh clone or a resumed cloud computer had none until its first
    full sync, and its first pull of master merged two chats' new rows as lines: a
    conflict (found 2026-10-25)."""
    try:
        import merge_state
        merge_state.install(ROOT)
    except Exception:  # noqa: BLE001  without the driver git merges lines, as it always did
        pass
    _identity()


def _identity() -> None:
    """A name for this copy's own commits where git has none. A new computer's git has no
    user.name or user.email until someone sets them, and every commit and merge then fails
    ("Author identity unknown"): the sync read that as "master does not merge cleanly".
    Set in this copy alone, never for the whole computer: their GitHub name and GitHub's
    private address for it (`<id>+<login>@users.noreply.github.com`, docs.github.com,
    "Setting your commit email address"), from gh when it is signed in, else the owner in
    the copy's GitHub address."""
    if git("config", "user.email", check=False).stdout.strip():
        return
    name = email = ""
    try:
        r = subprocess.run(["gh", "api", "user", "--jq", '[.id, .login, .name // ""] | @tsv'],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=15, stdin=subprocess.DEVNULL)
        parts = r.stdout.strip().split("\t") if r.returncode == 0 else []
        if len(parts) >= 2 and parts[0].isdigit() and parts[1]:
            email = f"{parts[0]}+{parts[1]}@users.noreply.github.com"
            name = (parts[2] if len(parts) > 2 else "").strip() or parts[1]
    except (OSError, subprocess.SubprocessError):
        pass
    if not email:
        url = git("remote", "get-url", "origin", check=False).stdout.strip()
        m = re.search(r"github\.com[:/]+([A-Za-z0-9-]+)/", url)
        owner = m.group(1) if m else "job-search"
        name, email = owner, f"{owner}@users.noreply.github.com"
    if not git("config", "user.name", check=False).stdout.strip():
        git("config", "user.name", name, check=False)
    git("config", "user.email", email, check=False)


def pull_master() -> int:
    """A session's first step: bring in what other chats merged to master. Never while a
    landing runs in this copy (_apart_from_a_landing)."""
    return _apart_from_a_landing(_pull_master)


def _pull_master() -> int:
    _driver()
    _undo_stopped_update()
    before = git("rev-parse", "-q", "--verify", "refs/remotes/origin/master", check=False).stdout.strip()
    if git("fetch", "-q", "origin", "master", check=False).returncode:
        print("sync_app: master could not be fetched; carrying on with the app check.")
        return 0
    now = git("rev-parse", "-q", "--verify", "refs/remotes/origin/master", check=False).stdout.strip()
    old = abandoned(before, now)
    if old:
        return after_rewrite(old)
    if git("merge-base", "--is-ancestor", "origin/master", "HEAD", check=False).returncode == 0:
        _level()
        return 0
    dirty = _unsaved()
    if dirty:
        print("sync_app: stopped, nothing changed. There are uncommitted changes, so master "
              "was not merged in; commit them (or set them aside), then run this again:")
        for line in dirty[:20]:
            print("  " + line)
        return 1
    # A clash in the person's own files is settled as a landing settles it (land.merge_in,
    # merge_state.settle), never left for a chat to do by hand: two chats that took the same
    # update a day apart stopped here on every call prep both had rebuilt (the 4.9.0
    # rehearsal). Only a clash in an app file still stops.
    app_before = app_tree(ROOT)
    try:
        import land
        merged, _lines = land.merge_in(ROOT, "origin/master")
    except ImportError:              # a copy older than the landing tool: a plain merge
        merged = git("merge", "-q", "--no-edit", "origin/master", check=False).returncode == 0
        if not merged:
            git("merge", "--abort", check=False)
    if not merged:
        print("sync_app: stopped, nothing changed. master does not merge cleanly into this "
              "branch: run `git merge origin/master` and settle it (RUNBOOK.md, \"Landing on master\", says how).")
        return 1
    print("sync_app: brought in master (what other chats merged).")
    _level()
    if app_before and app_tree(ROOT) != app_before:
        # Another chat's sync brought the update to master: the person's own tests are checked
        # against it here too, never only in the chat that took it (a person's copy, 2026-11-05:
        # five failed after an update another run took, and nothing here said so). In the
        # background: nothing waits on the whole suite (D2).
        own_tests_later()
    return 0


def _level() -> None:
    """This branch's copy on GitHub moved up with the master just taken in, where it has one
    (land.level): left behind, the cloud's check at the end of the turn counted master's own
    commits as this chat's, unpushed (a person's copy, 2026-11-16)."""
    try:
        import land
        land.level(ROOT)
    except Exception:  # noqa: BLE001  a copy older than the landing tool, or no network
        pass


# Which chat works in the main folder on this computer, and when it last said so: kept in
# that folder's own git directory, never committed.
MAIN_CHAT = "ljs-main-chat"
# How long a chat holds the main folder after its last sync there: a chat that carries on
# for days syncs before each piece of work, and one closed hours ago holds nothing.
MAIN_CHAT_HOURS = 6


def this_chat() -> str:
    return os.environ.get("CLAUDE_CODE_SESSION_ID") or ""


def own_folder(now: float | None = None, chat: str | None = None) -> str:
    """What a second chat on the person's computer is told, while it is still in their main
    folder: make one of its own. Two chats in one folder switch branches under each other
    and fight over git's index. The first chat works in the copy itself (CLAUDE.md, "On the
    person's own computer"), and was told to move all the same (2026-10-25): so the chat
    that syncs in the main folder holds it, and only another chat, while it does, is told.
    "" in the cloud, where every chat has its own container, in a folder already made for a
    chat, and for the chat that holds the main folder."""
    if CLOUD:
        return ""
    here = git("rev-parse", "--absolute-git-dir", check=False).stdout.strip()
    common = git("rev-parse", "--git-common-dir", check=False).stdout.strip()
    if not here or not common:
        return ""
    if not os.path.isabs(common):
        common = os.path.join(ROOT, common)
    if os.path.realpath(here) != os.path.realpath(common):
        return ""                                   # a worktree: this chat's own folder
    import time
    now = time.time() if now is None else now
    chat = this_chat() if chat is None else chat
    path = os.path.join(here, MAIN_CHAT)
    try:
        with open(path, encoding="utf-8") as fh:
            held, when = (fh.read().split() + ["", "0"])[:2]
        when = float(when)
    except (OSError, ValueError):
        held, when = "", 0.0
    if held and held != chat and now - when < MAIN_CHAT_HOURS * 3600:
        return ("sync_app: another chat is working in your main folder. Before any work, give "
                "this one a folder of its own: python3 tools/sync_app.py --worktree <a short "
                "name for this chat>, then run every command there. Two chats in one folder "
                "switch branches under each other.")
    if chat:
        try:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(f"{chat} {now:.0f}\n")
        except OSError:
            pass
    return ""


def branch_name(name: str, today: datetime.date | None = None) -> str:
    """chat/<name>-<date>, with -2, -3 and on when that branch is already here or on
    origin: a stale local branch with the day's name already existed once."""
    slug = re.sub(r"[^a-z0-9]+", "-", str(name or "chat").lower()).strip("-") or "chat"
    base = f"chat/{slug}-{(today or datetime.date.today()).strftime('%Y%m%d')}"
    taken = set(git("for-each-ref", "--format=%(refname:short)", "refs/heads",
                    "refs/remotes/origin", check=False).stdout.split())
    taken |= {t.split("/", 1)[1] for t in list(taken) if t.startswith("origin/")}
    out, n = base, 1
    while out in taken:
        n += 1
        out = f"{base}-{n}"
    return out


# Where a chat's own folder goes: inside this one, where Claude Code makes its own
# worktrees. A folder beside the repo (../<repo>-<name>, until 2026-10-25) is outside the
# project, and Claude Code puts a chat that `cd`s there back where it started ("Shell cwd
# was reset", https://code.claude.com/docs/en/tools-reference#bash-tool-behavior), so
# "work there" could not be done. Under .claude/worktrees/ a `cd` stays, EnterWorktree
# enters without asking (https://code.claude.com/docs/en/worktrees), and .gitignore keeps
# it out of the main folder's changes.
WORKTREES = os.path.join(".claude", "worktrees")


def _quoted(path: str) -> str:
    """A path as a shell reads it: quoted when it has a space, a quote or a backslash
    (a Windows path printed bare broke on "My Documents" and lost every backslash)."""
    if re.fullmatch(r"[\w@%+=:,./-]+", path):
        return path
    return "'" + path.replace("'", "'\\''") + "'"


def worktree(name: str) -> int:
    """A folder of this chat's own: .claude/worktrees/<name>, on a new branch from master.

    Two chats on one computer shared one folder, with the other chat's branch checked
    out: a branch switch by one changes the other's files under it, and they fight over
    git's index. Each local chat works in its own worktree and removes it when its pull
    request lands (`git worktree remove <folder>`, from the main folder). Files git does not
    carry (the connections export) are read from the main folder (person.local_state).

    When master cannot be fetched (no network, no sign-in yet) the folder is made from the
    master this computer last fetched, saying so with git's own words, rather than not at
    all: a second chat with no folder of its own is the thing this exists to prevent."""
    _driver()
    start = "origin/master"
    r = git("fetch", "-q", "origin", "master", check=False)
    if r.returncode:
        why = _git_error(r)
        if git("rev-parse", "-q", "--verify", "refs/remotes/origin/master",
               check=False).returncode:
            print(f"sync_app: master could not be fetched ({why}), and this computer has no "
                  "copy of it yet, so no folder was made.")
            return 1
        print(f"sync_app: master could not be fetched ({why}); the folder starts from the "
              "copy this computer fetched last, and the next sync brings it up to date.")
    slug = re.sub(r"[^a-z0-9]+", "-", str(name or "").lower()).strip("-") or "chat"
    parent = os.path.join(ROOT, WORKTREES)
    folder = os.path.join(parent, slug)
    n = 1
    while os.path.exists(folder):
        n += 1
        folder = os.path.join(parent, f"{slug}-{n}")
    branch = branch_name(slug)
    os.makedirs(parent, exist_ok=True)
    r = git("worktree", "add", "-q", "-b", branch, folder, start, check=False)
    if r.returncode:
        print(f"sync_app: no worktree made: {(r.stderr or r.stdout).strip()[:200]}")
        return 1
    print(f"sync_app: this chat's own folder is {_quoted(folder)}, on branch {branch}, from "
          "master. Work there from now on (cd into it: it is inside this folder, so the chat "
          "stays there); when its pull request lands, from this main folder: "
          f"git worktree remove {_quoted(folder)}")
    return 0


def check() -> int:
    base = installed()
    if git("merge-base", "--is-ancestor", APP, "HEAD", check=False).returncode == 0:
        print("sync_app: up to date with the app.")
    elif base is None:
        print("sync_app: never synced. The first update merges the app as unrelated history.")
    else:
        n = git("rev-list", "--count", f"HEAD..{APP}").stdout.strip()
        print(f"sync_app: {n} app commit(s) to bring in.")
    changed, extra = drift(app=base)
    if base is not None:
        # Behind is not drift: only files edited here since the last sync count.
        mine = set(git("diff", "--name-only", "--no-renames", base, "HEAD").stdout.split())
        changed = [p for p in changed if p in mine]
    print(f"  drift: {len(changed)} app-owned file(s) edited here"
          + (" (the next update puts them back): " + ", ".join(changed[:8]) if changed else ""))
    if extra:
        print(f"  {len(extra)} app-owned file(s) here that the app does not have (kept)")
    return 0


def adopt() -> int:
    if merge_base() is not None:
        print("sync_app: already connected to the app; use a plain sync.")
        return 0
    changed, extra = drift()
    if changed or extra:
        print("sync_app: stopped, nothing changed. --adopt needs every app-owned file "
              "identical to the app's, and these are not:")
        for p in changed[:20]:
            print(f"  differs or missing here: {p}")
        for p in extra[:20]:
            print(f"  only here: {p}")
        return 1
    before = git("rev-parse", "HEAD^{tree}").stdout.strip()
    r = git("merge", "-q", "--allow-unrelated-histories", "-s", "ours", "-m",
            "Connect to the app: its history recorded as merged, no file changed", APP, check=False)
    if r.returncode != 0:
        return _abort("The merge failed: " + r.stderr.strip(), [])
    if git("rev-parse", "HEAD^{tree}").stdout.strip() != before:
        print("sync_app: the adopt merge changed the tree, which it must not; undo it with "
              "`git reset --hard HEAD^` before anything else.")
        return 1
    print("sync_app: connected. Every app-owned file was already the app's; from now on a "
          "sync brings only the app's new commits.")
    return 0



def _utf8_stdio() -> None:
    """The terminal in UTF-8 whatever the computer's code page (python_floor.utf8_stdio): a
    name with "Ł" in it stopped this on a cp1252 Windows terminal. Never raises."""
    try:
        import python_floor
        python_floor.utf8_stdio()
    except Exception:  # noqa: BLE001
        pass


# The runs that are the day's check: a plain run, --if-stale and --update.
_NOT_THE_CHECK = ("--check", "--adopt", "--own-tests", "--own-test-risks", "--own-tests-record",
                  "--own-tests-check",
                  "--pull",
                  "--worktree", "--app-watch-run", "-h", "--help")


def starter_role(role: str = "") -> bool:
    """Is this the chat that starts the chats on the person's computer (tools/computer.py, the
    starter)? By its word (`--role starter`), or, for one made before it said so, as
    app_listen.starter_here knows it. Its processes are told too (app_listen.ROLE_ENV), so the
    improvements' check that runs from the file an update brought in knows it. The starter was
    told by this check to bring the page up to date, start the improvements and file app
    reports, all of which its own prompt forbids, and the end-of-turn hook held it until it
    started them (issue #282). Never breaks the run."""
    try:
        import app_listen
        here = role == "starter" or app_listen.starter_here()
        if here:
            os.environ[app_listen.ROLE_ENV] = "starter"
            app_listen.remember_starter()
        return here
    except Exception:  # noqa: BLE001  never a reason for the check to stop
        return role == "starter"


# Set by a run in the starter (starter_role): it hears the update itself and nothing else.
_STARTER = [False]


def main(argv: list[str]) -> int:
    _STARTER[0] = False
    rc = _main(argv)
    if rc != 0 and not any(a in _NOT_THE_CHECK for a in argv) and not is_the_app():
        # A check that could not finish: when it was tried (the hook waits RETRY_HOURS before
        # asking again), and the page's steps all the same (X-46), from what is on disk.
        _record_tried()
        if not _STARTER[0]:
            say_page()
    if not any(a in _NOT_THE_CHECK for a in argv) and not _STARTER[0]:
        # Last, whatever the run did: the setting a chat follows over its own history.
        line = setting_line()
        if line:
            print(line)
    return rc


def _main(argv: list[str]) -> int:
    _utf8_stdio()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="report only; change nothing")
    mode.add_argument("--update", action="store_true",
                      help="take the waiting update, whatever the setting: the person said so")
    mode.add_argument("--adopt", action="store_true",
                      help="once, for the repo the app was built from")
    mode.add_argument("--if-stale", action="store_true",
                      help="master, then the app, unless today's check already ran")
    mode.add_argument("--if-moved", action="store_true",
                      help="a new chat's check: as --if-stale, and on a day already checked "
                           "too where what this copy follows moved since its last merge")
    mode.add_argument("--own-tests", action="store_true",
                      help="which of the person's own tests fail on this tree, and what to do")
    mode.add_argument("--own-test-risks", action="store_true",
                      help="the person's own tests that reach into private parts of the app")
    mode.add_argument("--pull", action="store_true",
                      help="a session's first step: bring in master, and never merge a "
                           "rewritten one")
    mode.add_argument("--worktree", metavar="NAME",
                      help="a folder of this chat's own, inside this one, on a new branch from "
                           "master: for a second chat on the same computer")
    # The own tests' run in the background, started by a sync (own_tests_later): never by hand.
    mode.add_argument("--own-tests-record", dest="own_tests_record", action="store_true",
                      help=argparse.SUPPRESS)
    # The app watch's own process, started by a sync (app_watch): never run by hand.
    mode.add_argument("--app-watch-run", dest="app_watch_run", action="store_true",
                      help=argparse.SUPPRESS)
    ap.add_argument("--on", default="", metavar="MODEL",
                    help="the model this session runs on: the day's work is checked against it")
    ap.add_argument("--tools", default=None, metavar="LIST",
                    help="the browser tools this chat has (browser, chrome, chrome-off, enable, "
                         "none): the place check says what to do, once in a chat")
    ap.add_argument("--role", default="", choices=("", "starter"),
                    help="starter: the chat that starts the chats on the person's computer, "
                         "which takes the update and hears nothing else of the check")
    if argv[:1] == ["--own-tests-check"]:
        # The check's own run (tools/ci_local.sh): what follows is the landing's set-aside list.
        return own_tests_check(ROOT, argv[1:])
    a = ap.parse_args(argv)
    if a.role or not any(x in _NOT_THE_CHECK for x in argv):
        _STARTER[0] = starter_role(a.role)
    starter = _STARTER[0]
    if run_git(ROOT, "--version").returncode == 127:
        print(NO_GIT)
        return 1
    if a.own_tests:
        failures = own_test_failures()
        record_own_tests(ROOT, failures)
        text = own_tests_report(failures or [])
        print(text or ("Your own tests pass on this tree." if failures == [] else
                       "Your own tests could not be run."))
        risk = own_test_risks_report(own_test_risks())
        if risk:
            print(risk)
        return 1 if failures else 0
    if a.own_tests_record:
        return own_tests_record_once(ROOT)
    if a.own_test_risks:
        risk = own_test_risks_report(own_test_risks())
        if risk:
            print(risk)
        return 0
    if a.worktree:
        return worktree(a.worktree)
    if a.app_watch_run:
        return run_app_watch()
    if (a.pull or a.if_stale or a.if_moved) and not is_the_app():
        hint = own_folder()
        if hint:
            print(hint)
    if a.pull:
        return pull_master()
    if is_the_app():
        print("sync_app: this is the app itself; nothing to sync.")
        return 0
    if a.if_stale or a.if_moved:
        if not stale() and not (a.if_moved and moved()):
            print("sync_app: already checked today.")
            if starter:
                return 0
            # A new chat on a day already checked still hears these: each chat runs on its
            # own cloud computer, so blocked job sites are checked for every chat. The page
            # first: a chat kept open for days heard about it only from the day's first
            # check, last, under the job sites' block (the stranger audit, X-52). What the
            # app watch found in the background since, before all of it.
            app_watch_said()
            say_page()
            network_check()
            place_check(a.tools)
            return 0
        # The update follows: an edit to an app file is kept aside now, as it would be then.
        _apart_from_a_landing(lambda: (_undo_stopped_update(), 0)[1])
        dirty = _unsaved(update=updates() == "auto")
        if dirty:
            return _stop_dirty(dirty)  # changing nothing
        rc = pull_master()
        if rc:
            return rc
    if a.check:
        # Said at once: the look reaches the app over the network, and said nothing for minutes.
        print("sync_app: looking at the app; nothing is changed.", flush=True)
        _NET["timeout"] = CHECK_NET_TIMEOUT
    err = fetch()
    if err:
        print(f"sync_app: {err}")
        return 2
    if not a.adopt:  # adopting compares against master, whatever the channel
        print(f"sync_app: {follow()}.")
    _APP_PORTALS[:] = [_regex(g) for g in app_portals()]
    if a.check:
        rc = check()
        upgrades("--list")
        return rc
    if a.adopt:
        return adopt()
    before = git("rev-parse", "HEAD", check=False).stdout.strip()
    # Updates arrive by themselves, unless the person's own profile says they wait for their
    # word: then only --update takes one and every other run looks and changes nothing.
    rc = sync() if a.update or updates() == "auto" else look()
    if rc == 0:
        if not _STEPPED_ASIDE:
            _record_check()
        landed = git("rev-parse", "HEAD", check=False).stdout.strip() != before
        if starter:
            # The update is in; nothing else of the check is the starter's (issue #282). The
            # improvements' check runs for its record of the day alone (profile_upgrades.py
            # reads the role this process was given).
            upgrades("--after-sync", landed=landed)
            return rc
        if landed:
            own_tests_later()
        app_watch(landed)
        said = plain_state_endings()
        if said:
            print("sync_app: " + said)
        n = lf_checkout()
        if n:
            print(f"sync_app: {n} file(s) on this computer given plain line endings, as the "
                  "app now keeps them; nothing in them changed")
        # The improvements, then the page (profile_upgrades.say_page, at their end), then the
        # job sites: a chat that stopped at the job sites' block to wait for the person never
        # reached the page's line (X-52).
        upgrades("--after-sync", landed=landed)
        network_check()
        model_check(a.on)
        place_check(a.tools)
    return rc


def say_page() -> None:
    """The person's page, missing or behind the code on disk, said by this run too: by a check
    already run today (X-52) and by one that stopped (X-46), where the page steps came only
    from a check that finished. Never breaks the run."""
    try:
        here = os.path.join(ROOT, "tools")
        if here not in sys.path:
            sys.path.insert(0, here)
        import app_setup
        said = app_setup.page_line()
    except Exception:  # noqa: BLE001  an older or half-made copy: the start says it
        said = ""
    if said:
        print(said)


# How long a check that could not finish is left before the hook asks for it again: it asked
# before every message, and every one failed the same way (the stranger audit, X-71).
RETRY_HOURS = 3


def _record_tried(root: str | None = None) -> None:
    p = _stamp_path(root)
    if p:
        try:
            with open(p + "-tried", "w", encoding="utf-8", newline="\n") as fh:
                fh.write("%d\n" % int(__import__("time").time()))
        except OSError:
            pass


def retry_due(now: float | None = None) -> bool:
    """True unless today's check was tried and could not finish in the last RETRY_HOURS."""
    import time
    p = _stamp_path()
    try:
        with open(p + "-tried", encoding="utf-8") as fh:
            at = float(fh.read().split()[0])
    except (OSError, TypeError, ValueError, IndexError):
        return True
    return (time.time() if now is None else now) - at >= RETRY_HOURS * 3600


# A failure that names a part of the app no longer there: the test pinned how the app
# was built, not what it does for the person.
_GONE = (re.compile(r"AttributeError: module '([\w.]+)' has no attribute '(\w+)'"),
         re.compile(r"ImportError: cannot import name '(\w+)' from '([\w.]+)'"),
         re.compile(r"ModuleNotFoundError: No module named '([\w.]+)'"),
         # mock.patch's own wording for a name that is not there to patch
         re.compile(r"AttributeError: <module '([\w.]+)' from [^>]*> does not have the attribute '(\w+)'"))


def _app_module(root: str, name: str) -> bool:
    """Is `name` one of the app's modules (tools/<name>.py, or a package there)?"""
    path = os.path.join(root, "tools", *name.split("."))
    return os.path.isfile(path + ".py") or os.path.isdir(path) or name.split(".")[0] == "openroles"


def _gone(root: str, message: str) -> str:
    """"module.name" when a failure names a part of the app the update removed, else ""."""
    for n, rx in enumerate(_GONE):
        m = rx.search(message or "")
        if not m:
            continue
        module, name = ((m.group(2), m.group(1)) if n == 1 else
                        (m.group(1), "") if n == 2 else (m.group(1), m.group(2)))
        if _app_module(root, module) or (n == 2 and module.split(".")[0] == "openroles"):
            return f"{module}.{name}" if name else module
    return ""


def own_test_failures(root: str | None = None, only: list[str] | None = None
                      ) -> list[tuple[str, str]] | None:
    """[(test, failure message)] for the person's own tests (profile/tests) that fail on
    this tree, or None when there are none to run or they could not be run. `only`: just
    these tests (as a record names them), the others not run."""
    import tempfile
    import xml.etree.ElementTree as ET
    root = root or ROOT
    tests = os.path.join(root, "profile", "tests")
    if not os.path.isdir(tests):
        return None
    if only is not None:
        import land
        ids = [i for i in (land._node_id(root, n) for n in only) if i]
        if not ids:
            return None
        tests_args = ids
    else:
        tests_args = [tests]
    with tempfile.TemporaryDirectory() as tmp:
        report = os.path.join(tmp, "report.xml")
        try:
            # No compiled copies left in profile/tests/__pycache__ to be committed.
            # A test file that no longer imports (an update took away a name it uses) is
            # named with the rest, never "could not be run": stopped there, the save that sets
            # them aside had nothing to set aside, and every save stopped (audit SV-3).
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                "--tb=no", "--continue-on-collection-errors",
                                f"--junitxml={report}", *tests_args], cwd=root, text=True,
                               capture_output=True, timeout=300,
                               env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                               encoding="utf-8", errors="replace")
        except (OSError, subprocess.TimeoutExpired):
            return None
        if r.returncode != 1 or not os.path.isfile(report):   # 0 clean; 5 none collected
            return [] if r.returncode in (0, 5) else None
        out = []
        for case in ET.parse(report).iter("testcase"):
            bad = case.find("failure")
            if bad is None:
                bad = case.find("error")
            if bad is not None:
                name = f"{case.get('classname', '')}::{case.get('name', '')}".strip(":")
                out.append((name, bad.get("message") or (bad.text or "")[:300]))
        return out


# The most the person hears about their own checks after an update: they are Claude's to
# keep in line, never a question.
OWN_CHECKS_SAID = "Your setup's own checks are up to date with the new version."


def own_tests_report(failures: list[tuple[str, str]], root: str | None = None) -> str:
    """What the sync says about the person's own tests the update broke, or ""."""
    if not failures:
        return ""
    root = root or ROOT
    gone: dict[str, int] = {}
    changed = []
    for name, message in failures:
        part = _gone(root, message)
        if part:
            gone[part] = gone.get(part, 0) + 1
        else:
            changed.append(name)
    changed = runnable(changed, root)
    # For Claude, never the person: a chat passed "Your own tests: 2 now fail" on to someone
    # who had never seen a test (2026-10-22).
    lines = [f"Claude, not for the person: their own tests, {len(failures)} now fail after "
             "this update."]
    if gone:
        n = sum(gone.values())
        parts = ", ".join(f"{k} ({v})" for k, v in sorted(gone.items(), key=lambda x: -x[1])[:6])
        lines.append(f"  {n} use parts of the app this update removed: {parts}. What they checked "
                     "moved, and the app's own tests cover the app's behaviour. Rewrite each that "
                     "pins the person's own data through the app's public names (a job board "
                     "through tools/offline_boards.py), and retire the rest.")
    if changed:
        lines.append(f"  {len(changed)} check behaviour the update changed: "
                     + "; ".join(changed[:6]) + (f"; and {len(changed) - 6} more" if len(changed) > 6 else "")
                     + ". Bring each in line with the CHANGELOG; where the change itself looks "
                     "wrong, bring the test in line all the same and note the app bug the way the "
                     "profile says.")
    # Nothing here is the person's to do or to answer: a chat told them "I'll flag those for
    # you to update yourself" (2026-10-22), and the maintainer's word is that the app does
    # everything with no input from them.
    # Never held for: saves set these aside meanwhile (tools/land.py), and the own-tests
    # improvement is queued for a background agent (2026-11-06).
    lines.append("Claude: nothing waits on them: saves set them aside, and bringing them in "
                 "line is queued as a background improvement (own-tests) that needs nobody; "
                 "it rewrites, retires and brings in line as above, changing only what the "
                 "update changed, and commits it as \"Your own checks were brought in line with "
                 "the update.\" with no question to the person. Tell the person nothing about it "
                 f"beyond one plain line at most: \"{OWN_CHECKS_SAID}\"")
    lines.append("Each runs with python3 -m pytest \"<its id>\" (never python3 -m unittest, "
                 "which finds Python's own module called profile first). "
                 "`python3 tools/sync_app.py --own-tests` says this again at any time.")
    return "\n".join(lines)


def own_test_risks(root: str | None = None) -> dict[str, list[str]]:
    """{test file: ["module._name", ...]} for the person's own tests that reach into a
    private part of the app: a name starting with an underscore on one of the app's
    modules, imported, read, or patched by name. They pass today and break the day the
    app changes that part, which is what 3.5.0 did to dozens of them at once."""
    import ast
    root = root or ROOT
    tests = os.path.join(root, "profile", "tests")
    out: dict[str, list[str]] = {}
    if not os.path.isdir(tests):
        return out

    def private(name: str) -> bool:
        return name.startswith("_") and not name.startswith("__")

    for base, _dirs, files in os.walk(tests):
        for fn in sorted(files):
            if not fn.endswith(".py"):
                continue
            path = os.path.join(base, fn)
            try:
                tree = ast.parse(open(path, encoding="utf-8").read())
            except (OSError, SyntaxError, ValueError):
                continue
            alias: dict[str, str] = {}
            found: list[str] = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for a in node.names:
                        if _app_module(root, a.name):
                            alias[(a.asname or a.name).split(".")[0]] = a.name
                            if any(private(part) for part in a.name.split(".")):
                                found.append(a.name)
                elif isinstance(node, ast.ImportFrom) and node.module and _app_module(root, node.module):
                    for a in node.names:
                        if private(a.name) or any(private(p) for p in node.module.split(".")):
                            found.append(f"{node.module}.{a.name}")
                        elif _app_module(root, f"{node.module}.{a.name}"):
                            alias[a.asname or a.name] = f"{node.module}.{a.name}"
            for node in ast.walk(tree):
                if (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
                        and node.value.id in alias and private(node.attr)):
                    found.append(f"{alias[node.value.id]}.{node.attr}")
                elif isinstance(node, ast.Call):
                    args = node.args
                    # mock.patch("module._name") and mock.patch.object(module, "_name")
                    if (args and isinstance(args[0], ast.Constant) and isinstance(args[0].value, str)
                            and "." in args[0].value):
                        mod, _, name = args[0].value.rpartition(".")
                        if _app_module(root, mod) and private(name):
                            found.append(args[0].value)
                    if (len(args) > 1 and isinstance(args[0], ast.Name) and args[0].id in alias
                            and isinstance(args[1], ast.Constant) and isinstance(args[1].value, str)
                            and private(args[1].value)):
                        found.append(f"{alias[args[0].id]}.{args[1].value}")
            found += _source_reads(root, tree)
            if found:
                out[os.path.relpath(path, root).replace(os.sep, "/")] = sorted(set(found))
    return out


def _source_reads(root: str, tree) -> list[str]:
    """"the source of tools/<file>" for each app file a test reads as text: an
    `open(...)`, `.read_text()` or `.read_bytes()` whose path names one. A test that asserts
    what the code says rather than what it does breaks on any rewrite that keeps the
    behaviour: one read scrape_wide.py looking for "except Exception" around the boards."""
    import ast
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        reads = ((isinstance(f, ast.Attribute) and f.attr in ("read_text", "read_bytes", "open"))
                 or (isinstance(f, ast.Name) and f.id == "open"))
        if not reads:
            continue
        words = [c.value for c in ast.walk(node) if isinstance(c, ast.Constant)
                 and isinstance(c.value, str)]
        for w in words:
            if not w.endswith(".py"):
                continue
            rel = w.replace("\\", "/")
            rel = rel if rel.startswith("tools/") else "tools/" + rel.rsplit("/", 1)[-1]
            if os.path.isfile(os.path.join(root, *rel.split("/"))) and (
                    w.startswith("tools/") or "tools" in words):
                out.append(f"the source of {rel}")
    return out


def own_test_risks_report(risks: dict[str, list[str]]) -> str:
    """One note for the person's tests that will break when the app changes a private part."""
    if not risks:
        return ""
    names = sorted({n for v in risks.values() for n in v})
    return (f"Note: {len(risks)} of your own test file(s) reach into private parts of the app "
            f"or read its source as text ({', '.join(names[:5])}"
            f"{', ...' if len(names) > 5 else ''}): they pass now and break when the app changes "
            "those parts. Claude: when next working in these files, move them onto public names "
            "and what the code does (a job board through tools/offline_boards.py), keeping every "
            "assertion: " + "; ".join(sorted(risks)[:4]) + ("; ..." if len(risks) > 4 else ""))


# In the repository's .git, never committed: the sync commit the person's own tests last
# ran on, so they run once for each update whichever copy of this file brought it.
OWN_TESTS_MARK = "ljs_own_tests_ran_on"
SYNC_SUBJECT = "Sync from the app"


def _git_out(root: str, *args: str) -> str:
    r = run_git(root, *args)
    return r.stdout.strip() if r.returncode == 0 else ""


def _mark_path(root: str) -> str:
    gd = _git_out(root, "rev-parse", "--git-dir")
    return os.path.join(root, gd, OWN_TESTS_MARK) if gd and not os.path.isabs(gd) else (
        os.path.join(gd, OWN_TESTS_MARK) if gd else "")


OWN_TESTS_RECORD = "ljs_own_tests.json"


def tests_tree(root: str) -> str:
    """The committed tree of profile/tests: a record is current while this is unchanged."""
    return _git_out(root, "rev-parse", "HEAD:profile/tests")


def app_tree(root: str) -> str:
    """The committed tree of the app's code (tools/), which the person's tests check: a record
    made on another is out of date, whatever their tests' own tree says."""
    return _git_out(root, "rev-parse", "HEAD:tools")


def _tests_edited(root: str) -> bool:
    """profile/tests changed in the folder since the last commit (a test being brought in
    line, not committed yet)."""
    return bool(_git_out(root, "status", "--porcelain", "--", "profile/tests"))


def record_own_tests(root: str, failures) -> None:
    """What the last run of the person's own tests found, for the own-tests upgrade: each
    failing test, its message, and the removed part of the app it names, if any."""
    mark = _mark_path(root)
    if not mark:
        return
    if failures is None:
        # The tests could not run (pytest missing, or a file that does not import): what
        # the last run found stands, stamped with this tree so the upgrade's check does
        # not run the whole suite again every time it looks.
        got = own_tests_record(root) or {}
        out = {"tree": tests_tree(root), "app": app_tree(root),
               "failures": got.get("failures") or [], "could_not_run": True}
    else:
        out = {"tree": tests_tree(root), "app": app_tree(root),
               "failures": [[n, (m or "")[:300], _gone(root, m)] for n, m in failures]}
    try:
        with open(os.path.join(os.path.dirname(mark), OWN_TESTS_RECORD), "w",
                  encoding="utf-8", newline="\n") as fh:
            json.dump(out, fh)
    except OSError:
        pass


def own_tests_record(root: str) -> dict | None:
    mark = _mark_path(root)
    if not mark:
        return None
    try:
        with open(os.path.join(os.path.dirname(mark), OWN_TESTS_RECORD), encoding="utf-8") as fh:
            got = json.load(fh)
    except (OSError, ValueError):
        return None
    return got if isinstance(got, dict) else None


def own_tests_owed(root: str | None = None, clean_too: bool = False) -> list[str]:
    """The person's own tests an update left failing and nobody has brought in line yet, by
    name, from the record the last run left in the git folder ([] when none, or no record).
    Run again only when the record says some failed and something they check has changed
    since (their tests, edited or committed, or the app's code), so a test brought in line
    leaves the list without being said again. `clean_too`: a record that says they all pass,
    made on other app code, is checked again as well (the upgrade's look after a sync)."""
    root = root or ROOT
    rec = own_tests_record(root)
    if not rec:
        return []
    app_now = app_tree(root)
    if not rec.get("failures"):
        if clean_too and rec.get("app") and rec["app"] != app_now:
            # Made on other app code: checked again in the background, never here, where a
            # command that starts work or the update check waited 71 seconds on it (D2).
            own_tests_later(root)
        return []
    if rec.get("app", app_now) != app_now:
        own_tests_later(root)          # the whole suite, on the new code, in the background
    elif rec.get("tree") != tests_tree(root) or _tests_edited(root):
        # Their tests changed (being brought in line): only the ones that failed are run again,
        # in seconds, never the whole suite.
        again = own_test_failures(root, only=[str(f[0]) for f in rec["failures"] if f])
        # Could not run (None): the record is stamped with this tree all the same, its
        # failures kept, so the next look does not run them again (the review of D2).
        record_own_tests(root, again)
        rec = own_tests_record(root) or {}
    return [str(f[0]) for f in rec.get("failures") or [] if f]


# The most test processes the person's own tests take: "-n auto" started about 25 on a large
# computer for a suite that takes 41 seconds in four (CS-1, 2026-11-10).
OWN_WORKERS = 4
NO_XDIST = ("  pytest-xdist is not installed for this Python, so your own tests run in one "
            "process, more slowly")


def _xdist() -> bool:
    import importlib.util
    return importlib.util.find_spec("xdist") is not None


def failed_ids(root: str, report: str) -> list[str]:
    """The pytest ids of the tests a junit report says failed or could not be collected."""
    import xml.etree.ElementTree as ET
    import land
    out = []
    try:
        cases = list(ET.parse(report).iter("testcase"))
    except (OSError, ET.ParseError):
        return []
    for case in cases:
        if case.find("failure") is not None or case.find("error") is not None:
            name = f"{case.get('classname', '')}::{case.get('name', '')}".strip(":")
            got = land._node_id(root, name)
            if got:
                out.append(got)
    return list(dict.fromkeys(out))


def own_tests_check(root: str, aside: list[str], run=subprocess.run, workers: int = 0) -> int:
    """The check's run of the person's own tests (tools/ci_local.sh): in parallel on at most
    OWN_WORKERS processes, and where some fail, only those once more in one process, so a test
    that fails only beside another never holds a save. The whole suite again in one process
    took about five minutes against 41 seconds, and its output was thrown away (CS-1). `aside`:
    the --deselect and --ignore arguments the landing gave. Prints what the last run printed."""
    import tempfile
    base = [sys.executable, "-m", "pytest", "profile/tests", "-q", "-p", "no:cacheprovider",
            "--continue-on-collection-errors", *aside]
    workers = workers or max(1, min(OWN_WORKERS, os.cpu_count() or 1))
    if _xdist() and workers > 1:
        with tempfile.TemporaryDirectory() as tmp:
            report = os.path.join(tmp, "own.xml")
            r = run(base + ["-n", str(workers), "--dist", "loadfile", f"--junitxml={report}"],
                    cwd=root, capture_output=True, text=True, encoding="utf-8",
                    errors="replace")
            if r.returncode in (0, 5):
                said = (r.stdout or "").rstrip().splitlines()
                print(said[-1] if said else "")
                return 0
            ids = failed_ids(root, report)
        if ids:
            r = run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                     "--continue-on-collection-errors", *ids], cwd=root)
            return 0 if r.returncode in (0, 5) else r.returncode
    elif not _xdist():
        print(NO_XDIST)
    r = run(base, cwd=root)
    return 0 if r.returncode in (0, 5) else r.returncode


def own_tests_later(root: str | None = None) -> bool:
    """own_tests in a process of its own, so nothing waits on the person's whole suite (71
    seconds in one copy, run inside the update check and the start: D2, 2026-11-10). What it
    finds is recorded and the own-tests improvement queued, as own_tests does, and the next
    command that starts work says it (own_tests_step). True when it started."""
    root = root or ROOT
    if not os.path.isdir(os.path.join(root, "profile", "tests")):
        return False
    mark = _mark_path(root)
    head = _git_out(root, "rev-parse", "HEAD")
    if mark and head:
        try:
            with open(mark, encoding="utf-8") as fh:
                if fh.read().strip() == "later " + head:
                    return False       # started for this commit already
        except OSError:
            pass
        try:
            with open(mark, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("later " + head)
        except OSError:
            pass
    kw = {"start_new_session": True} if os.name == "posix" else \
        {"creationflags": getattr(subprocess, "DETACHED_PROCESS", 0)
         | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
    try:
        _spawn([sys.executable, os.path.abspath(__file__), "--own-tests-record"], cwd=root,
               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
               close_fds=True, **kw)
    except OSError:
        return False
    return True


# One background run of the person's own tests at a time: two started three seconds apart
# at a container's start each ran the whole suite on a four-core machine (the maintainer's
# copy, 2026-12-09).
OWN_TESTS_LOCK = "ljs-own-tests-running"
OWN_TESTS_LOCK_S = 900          # a lock not touched for this long is a run that died
OWN_TESTS_TOUCH_S = 60          # a live run touches its lock this often: a suite of 25 minutes
                                # outlived a lock dated only at its start, and a second run
                                # started beside it (the maintainer's copy, 2026-12-10)


def _keep_lock_fresh(lock: str, every: float | None = None):
    """Touch `lock` every `every` seconds until the returned event is set."""
    import threading
    stop = threading.Event()

    def run():
        while not stop.wait(every or OWN_TESTS_TOUCH_S):
            try:
                os.utime(lock)
            except OSError:
                return
    threading.Thread(target=run, daemon=True).start()
    return stop


def own_tests_record_once(root: str | None = None) -> int:
    """`--own-tests-record`: own_tests, unless another run holds the lock (it covers this)."""
    root = root or ROOT
    dirs = _git_dirs(root)
    lock = os.path.join(dirs[0], OWN_TESTS_LOCK) if dirs else ""
    if lock:
        try:
            if time.time() - os.path.getmtime(lock) > OWN_TESTS_LOCK_S:
                os.remove(lock)
        except OSError:
            pass
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        except OSError:
            return 0                    # another run is at it
    fresh = _keep_lock_fresh(lock) if lock else None
    try:
        own_tests(root)
    finally:
        if fresh is not None:
            fresh.set()
        if lock:
            try:
                os.remove(lock)
            except OSError:
                pass
    return 0


def _spawn(cmd: list[str], **kw):
    """A process of its own, not waited for (tests stand in for it)."""
    return subprocess.Popen(cmd, **kw)


# Said first by every command that starts work (app.py start, wake and view, the brief's run)
# while it holds, until they pass: a page helper took two jobs after an update had left five
# of the person's own tests failing, and neither could be saved, since every landing runs them
# (a person's copy, 2026-11-05). For Claude; the person hears OWN_CHECKS_SAID at most.
# Since 2026-11-06 nothing waits on them: each save sets the tests an update broke aside
# (tools/land.py) and bringing them in line is queued as the own-tests improvement, which the
# app's hook has a chat start in the background. A short job's chat told to do it first
# missed the line, and five tests held its finished work (the maintainer's copy).
OWN_TESTS_STEP = ("Claude: {n} of the person's own tests fail after an update ({names}; "
                  "each runs with python3 -m pytest \"<it>\", never python3 -m unittest, "
                  "which finds Python's own module called profile first). "
                  "Nothing waits on them: saves set them aside, and bringing them in line is "
                  "queued as a background improvement (own-tests) that needs nobody. Go on with "
                  "the work; where this chat is not on one big job and nothing has started it, "
                  "start one background agent (Agent tool, model sonnet, isolation worktree, so "
                  "a save made meanwhile never takes half of it) that follows "
                  ".claude/commands/upgrade.md for own-tests, and when it ends with \"Finished "
                  "the improvements\", merge its branch. Tell the person at most: \"{said}\"")


def runnable(names, root: str | None = None) -> list[str]:
    """Each test as the pytest id that runs it ("profile/tests/test_x.py::A::test_b"), each
    once. A record kept one test under two spellings, its junit name and its id, and the step
    named it twice; and the junit name ("profile.tests.test_x.A::test_b") cannot be run at all:
    `python3 -m unittest profile.tests...` finds Python's own module called profile first
    (the maintainer's copy, 2026-12-05 and 12-09)."""
    import land
    root = root or ROOT
    out = []
    for n in names or ():
        got = land._node_id(root, str(n)) or str(n)
        if got not in out:
            out.append(got)
    return out


def own_tests_step(root: str | None = None) -> str:
    """OWN_TESTS_STEP while the person's own tests an update broke still fail, else ""."""
    try:
        names = runnable(own_tests_owed(root), root)
    except Exception:  # noqa: BLE001  never in the way of the work it comes before
        return ""
    if not names:
        return ""
    return OWN_TESTS_STEP.format(n=len(names), names="; ".join(names[:4]) + (
        f"; and {len(names) - 4} more" if len(names) > 4 else ""), said=OWN_CHECKS_SAID)


def own_tests(root: str | None = None) -> None:
    """After an update lands, the person's own tests (profile/tests), which may have pinned
    how the app worked before: each that now fails is named with why, never left for the
    next ci_local.sh run to find. A person's copy of an old discovery test asserted the
    old search shape for days after the app changed it, and when 3.5.0 moved the employer
    boards into openroles, the maintainer's own tests failed by the dozen on names it
    removed and the sync said nothing, because the copy of this file that ran the sync
    predated the check."""
    root = root or ROOT
    failures = own_test_failures(root)
    record_own_tests(root, failures)
    if failures:
        # Queued at once for the background step that brings them in line (own-tests).
        try:
            import profile_upgrades
            profile_upgrades.queue_own_tests(root)
        except Exception:  # noqa: BLE001  the sync's own listing names it too
            pass
    text = own_tests_report(failures or [], root)
    if text:
        print(text)
    mark = _mark_path(root)
    if mark:
        try:
            with open(mark, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(_git_out(root, "rev-parse", "HEAD"))
        except OSError:
            pass


def own_tests_after_sync(root: str | None = None) -> None:
    """The own-tests check for a sync whose copy of this file is older than the check:
    `profile_upgrades.py --after-sync` is always the copy the sync just brought in, so it
    calls this, and it runs once for the sync commit at HEAD."""
    root = root or ROOT
    if not _git_out(root, "log", "-1", "--format=%s").startswith(SYNC_SUBJECT):
        return
    mark = _mark_path(root)
    head = _git_out(root, "rev-parse", "HEAD")
    try:
        with open(mark, encoding="utf-8") as fh:
            if fh.read().strip() == head:
                return
    except OSError:
        pass
    own_tests_later(root)


WATCHED = "ljs-app-watch-day"       # in the git folder: the day the app watch last finished
# In the git folder: what the last look in the background printed, said once by the next sync
# or --if-stale; when one was last started; and the lock a running look holds.
WATCH_SAID = "ljs-app-watch-said"
WATCH_STARTED = "ljs-app-watch-started"
WATCH_LOCK = "ljs-app-watch-running"
WATCH_AGAIN_S = 3600                # a look started this long ago that never marked the day
WATCH_LOCK_S = 600                  # a lock older than this is a look that died


def _watch_file(name: str) -> str | None:
    dirs = _git_dirs(ROOT)
    return os.path.join(dirs[0], name) if dirs else None


def app_watch_said() -> None:
    """What the last look in the background printed (a finding, or that it could not reach
    the app), said once, where the look itself used to say it. And, in the maintainer's own
    copy, app bugs a chat checked but could not file (tools/app_bug.py held_line)."""
    try:
        import app_bug
        held = app_bug.held_line()
    except Exception:  # noqa: BLE001  never a reason for the sync to stop
        held = ""
    if held:
        print(held)
    path = _watch_file(WATCH_SAID)
    try:
        with open(path, encoding="utf-8") as fh:
            said = fh.read().rstrip()
        os.remove(path)
    except (OSError, TypeError):
        return
    if said:
        print(said)


def app_watch(landed: bool = False, popen=None) -> None:
    """In the maintainer's own repo only: the public app checked for this repo's names
    (tools/app_watch.py), once a day with the sync, and again when the sync took an update.
    Anyone else's repo prints nothing. A finding goes first in the reply; it never changes
    the sync's exit code. It builds the denylist from the whole history of the state files
    and reads every branch of the app, and it ran on every sync: a `--on` run on a day with
    no update took over two minutes (the maintainer's copy, 2026-11-05). Once a day it still
    held the day's first --if-stale past two minutes, so the chat moved it to the background
    and the search waited (2026-11-06): the look now runs in a process of its own
    (`--app-watch-run`), and what it prints is said by the next sync or --if-stale."""
    script = os.path.join(ROOT, "tools", "app_watch.py")
    if not os.path.isfile(script) or not maintainers():
        return
    app_watch_said()
    mark = _watch_file(WATCHED)
    started = _watch_file(WATCH_STARTED)
    if mark and not landed:
        try:
            with open(mark, encoding="utf-8") as fh:
                if not _stale_day(fh.read().strip()):
                    return
        except OSError:
            pass
        try:
            # When it was started, as written on this process's own clock: a file's time is
            # the file system's, which a clock moved for the person's day (or a test's) does
            # not move, so a look started a minute ago read as a month old.
            with open(started, encoding="utf-8") as fh:
                at = fh.read().split()
            at = float(at[-1]) if len(at) > 2 else os.path.getmtime(started)
            if time.time() - at < WATCH_AGAIN_S:
                return                  # started lately: it says what it found when it ends
        except (OSError, TypeError, ValueError):
            pass
    kw = {"start_new_session": True} if os.name == "posix" else \
        {"creationflags": getattr(subprocess, "DETACHED_PROCESS", 0)
         | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
    try:
        (popen or subprocess.Popen)(
            [sys.executable, os.path.abspath(__file__), "--app-watch-run"], cwd=ROOT,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            close_fds=True, **kw)
    except OSError:
        return                          # the next sync tries again
    if started:
        try:
            with open(started, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("%s %d\n" % (_day_line(), time.time()))
        except OSError:
            pass


def run_app_watch() -> int:
    """The look itself, in its own process (`--app-watch-run`): what it prints is kept for the
    next sync to say, and the day is marked as before. One look at a time."""
    script = os.path.join(ROOT, "tools", "app_watch.py")
    lock = _watch_file(WATCH_LOCK)
    if not os.path.isfile(script) or not lock:
        return 0
    try:
        if time.time() - os.path.getmtime(lock) > WATCH_LOCK_S:
            os.remove(lock)
    except OSError:
        pass
    try:
        os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except OSError:
        return 0                        # another look is running: it covers this one
    try:
        try:
            r = subprocess.run([sys.executable, script], cwd=ROOT, text=True,
                               capture_output=True, timeout=300, encoding="utf-8",
                               errors="replace")
            said, rc = (r.stdout or "").rstrip(), r.returncode
        except (OSError, subprocess.TimeoutExpired):
            said, rc = "App watch: did not finish in five minutes; the next sync tries again.", 2
            # Tried again by the next sync, not an hour on: the start mark held every look
            # after a stopped one back for an hour (the page chat's audit, 2026-12-09).
            try:
                os.remove(_watch_file(WATCH_STARTED))
            except (OSError, TypeError):
                pass
        if said:
            path = _watch_file(WATCH_SAID)
            tmp = f"{path}.{os.getpid()}.tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(said + "\n")
            os.replace(tmp, path)
        # Only a look that reached the app counts as the day's: a finding is said again at
        # every sync until it is gone, and a failed reach tries again at the next.
        if rc == 0:
            with open(_watch_file(WATCHED), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(_day_line() + "\n")
    except OSError:
        pass
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass
    return 0


def network_check() -> None:
    """In a cloud chat, the job sites its cloud settings block, checked with the day's sync.

    A chat whose cloud settings reach only a few websites searched the web instead, said
    nothing about why, and showed jobs that had closed months before as leads
    (2026-10-22). Nobody may be left with a tool that does not work without knowing: the
    first thing they hear is the fix, every day until it is made."""
    if not CLOUD:
        return
    script = os.path.join(ROOT, "tools", "env_check.py")
    if not os.path.isfile(script) or not os.path.isdir(os.path.join(ROOT, "profile")):
        return
    try:
        r = subprocess.run([sys.executable, script, "--say", "--today"], cwd=ROOT, text=True,
                           capture_output=True, timeout=120, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return
    out = (r.stdout or "").strip()
    if out:
        print("Job sites blocked. Claude: after any line above about their page, tell the "
              "person this, in these words, and run no search until they say it is done:")
        print("\n".join("  " + ln for ln in out.splitlines()))
        for ln in (r.stderr or "").splitlines():
            if ln.startswith("[claude_surfaces:"):      # the steps are old: yours, never said
                print("Claude, not for them: " + ln)


def place_check(tools: str | None) -> None:
    """Is this chat the right place for what the person set up (tools/place.py)?

    Said once in a chat, whatever chat it is: run as its own process from the file
    the merge just brought in, like the model check, so it reaches a chat whose
    instructions were loaded before it existed. Never changes a setting.
    """
    script = os.path.join(ROOT, "tools", "place.py")
    if not os.path.isfile(script) or not os.path.isdir(os.path.join(ROOT, "profile")):
        return
    argv = [sys.executable, script, "check", "--once"]
    if tools is not None:
        argv += ["--tools", tools]
    try:
        r = subprocess.run(argv, cwd=ROOT, text=True, capture_output=True, timeout=60,
                           encoding="utf-8", errors="replace")
        out = (r.stdout or "").strip()
        if out and not out.startswith("place: this chat is the right place"):
            print(out)
    except (OSError, subprocess.TimeoutExpired):
        pass


def model_check(on: str) -> None:
    """The day's model check (tools/model_guide.py), once a day with the day's sync.

    A script cannot see which model a session runs on, and a line in CLAUDE.md asking
    for the check was skipped, so it rides on the command every session runs. Run as
    its own process, from the file the merge just brought in, like the upgrades.
    """
    script = os.path.join(ROOT, "tools", "model_guide.py")
    if not os.path.isfile(script):
        return
    if not on.strip():
        print('Model check: Claude, add --on "<the model this session runs on>" to this '
              "command and the day's work is checked against it.")
        return
    try:
        r = subprocess.run([sys.executable, script, "--on", on], cwd=ROOT, text=True,
                           capture_output=True, timeout=60, encoding="utf-8", errors="replace")
        if (r.stdout or "").strip():
            print(r.stdout.rstrip())
    except (OSError, subprocess.TimeoutExpired):
        pass


# The word profile_upgrades.py reads (its own LANDED) for "this sync took an update".
LANDED = "LJS_UPDATE_LANDED"


def upgrades(mode: str, landed: bool = False) -> None:
    """The profile upgrades this repo still needs (tools/profile_upgrades.py).

    Run as its own process, from the file the merge just brought in: this
    sync_app is the copy that was on disk before the merge, so the registry it
    could import would be the old one. After a sync the instant upgrades run and
    commit on their own; a check only lists. Never changes the exit code: a
    pending upgrade must not block anything. `landed`: this run took an update, so
    what it prints about the person's page brings the page's data up to date too.
    """
    script = os.path.join(ROOT, "tools", "profile_upgrades.py")
    if not os.path.isfile(script):
        return
    env = {k: v for k, v in os.environ.items() if k != LANDED}
    if landed:
        env[LANDED] = "1"
    try:
        # A look alone is quick; only applying them after a sync may take long. Up to ten
        # minutes for a look held the start back, and then said only "TimeoutExpired" (the
        # page chat's audit, 2026-12-09).
        r = subprocess.run([sys.executable, script] + ([] if mode == "--list" else [mode]),
                           cwd=ROOT, text=True, capture_output=True,
                           timeout=600 if mode == "--after-sync" else 120,
                           encoding="utf-8", errors="replace", env=env)
        out = (r.stdout or "").rstrip()
        if out:
            print(out)
        if r.returncode:
            print(f"profile upgrades: the check exited {r.returncode}: "
                  + ((r.stderr or "").strip().splitlines() or ["no error text"])[-1])
    except subprocess.TimeoutExpired:
        print("profile upgrades: the check took too long and was stopped; nothing was changed. "
              "Go on with the work: python3 tools/profile_upgrades.py --list says where they "
              "stand when there is time.")
    except OSError as e:
        print(f"profile upgrades: could not be checked ({type(e).__name__})")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
