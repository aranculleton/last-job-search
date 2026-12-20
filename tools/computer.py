#!/usr/bin/env python3
"""The computer side: the one thing the person's own computer is needed for, a LinkedIn read
in the Claude desktop app's own browser, done without them having to think about where.

Work that needs a LinkedIn read is sent to the computer (`to: computer`, tools/page_db.py
computer_only): no cloud chat claims, finishes or fails it. It is done in the best place
there is, tried in this order (`route`), and the page says which in one line:

  1. a chat already working on the computer takes it (`computer chat`); else the computer's
     own chat, "Last Job Search \u00b7 Your computer", kept open after an earlier job and
     watching a bell page of its own, is woken by republishing that bell (`ring computer
     chat`, the listener): no new chat, and nothing for the person to allow. The chat that set
     the computer up becomes it at its end (`become-listener`), or else the first chat on the
     computer that finishes its job while there is none; idle, it costs no turn: whoever rings
     it also leaves the ring in the person's copy, and its one background command
     (`listener-wait`) reads that on GitHub in code and ends, waking it, only when work is rung
     for it, so a watch that lapsed still reaches it; what it saves is landed by the next save
     made in the cloud (the page's chat, the brief, the daily tidy-up: land.py brings in every
     branch that waits), and it puts away the app's finished chats on the computer itself; one
     that does not answer is stale, and the work goes on down this list;
  2. a cloud chat starts a chat on the computer itself (`computer session`), which asks the
     person to allow it in the starter's chat each time, so it is the way only until the
     computer has its own chat, and the starter is made only then, on demand: the computer
     shows in list_environments as a bridge environment once its settings allow it
     (claude_surfaces: remote-control-settings, computer-bridge); create_session there, in
     Auto, named "Job search · <job> · <computer>", with a prompt complete from the start.
     Its results come back through the page's database and the person's copy, never a
     message between chats (claude_surfaces: session-approvals), and the starter chat, "Last
     Job Search · Computer link" (STARTER_TITLE; OLD_STARTER_TITLES before), archives it once its work is finished
     (`finished`), whichever chat answers the page by then;
  3. the scheduled task on the computer (claude_surfaces: routines-local) takes it on its
     next run, while the desktop app is open there (`computer task`); with nothing waiting it
     does nothing (`keep-alive`, kept for a task made before);
  4. a folder the computer offers to cloud chats (claude_surfaces: folder-attach), where it
     does (`computer folder`);
  5. a cloud chat lent the computer's browser (claude_surfaces: cloud-linked-browser) does it
     itself, as a computer chat (`linked browser`);
  6. nothing reaches the computer: the page says so in one line, with one action, and the
     person can paste the profiles instead (`paste`).

The computer says how it is in a heartbeat (`beat`), the page's `chats` record
`computer~<name>`: when it was last seen, which computer, whether Claude's browser is showing
and signed in to LinkedIn, whether it keeps its sign-in after the app quits, how the last
read went, the scheduled task, and the app's version there. From it `state` makes the one
line the page shows and, only while computer work waits and the person is needed, one To do
card. `check` is what the day's sync and the brief say about it.

Every computer run is measured from its own transcript (`measure`): the time each stage
took, tool calls by tool, LinkedIn pages by kind, web searches, tokens and an estimated cost
(claude_surfaces: session-usage), kept on the work item and in documents/computer_runs.json,
whose trend the brief reports (`trend`).

    python3 tools/computer.py beat <dump> [--browser shown|hidden|none]
        [--linkedin in|out|unknown] [--cookies on|off|unknown] [--read ok|stopped|none]
    python3 tools/computer.py state <dump> [--envs FILE]       # the page's one line, as JSON
    python3 tools/computer.py waiting <dump>                   # computer work and its chats
    python3 tools/computer.py route <dump> --chat ID [--envs FILE] [--folders FILE] [--tools T]
    python3 tools/computer.py started <dump> --work ID --session ID --env ID --computer NAME
    python3 tools/computer.py archived <dump> --work ID
    python3 tools/computer.py starter-woke <dump>              # the starter answered a wake
    python3 tools/computer.py starter-seen <dump> --status S   # get_session's word on a silent one
    python3 tools/computer.py starter-waits <dump> --on allow|mode|none  # the starter's own ask
    python3 tools/computer.py ring <dump> --chat ID --file F  # at a job's end: stay, or wake the starter
    python3 tools/computer.py listener-ready <dump> --chat ID --bell URL [--computer NAME]
    python3 tools/computer.py listener-rung <dump>             # its bell was republished
    python3 tools/computer.py listener-woke <dump> --chat ID [--file F]  # a wake: take, keep, rest
    python3 tools/computer.py listener-steps [--chat ID]       # what it does every wake
    python3 tools/computer.py listener-named <dump> --title T  # its rename, as it now reads
    python3 tools/computer.py become-listener <dump> --chat ID --file F  # the setup chat stays
    python3 tools/computer.py listener-wait --chat ID [--again]  # its wait: ends when rung
    python3 tools/computer.py keep-alive <dump> --file F       # a task made before: nothing now
    python3 tools/computer.py saved-here <dump> --chat ID     # its save kept here: said on the page
    python3 tools/computer.py tidy-folders [<dump>]           # the chats' merged, clean folders removed
    python3 tools/computer.py signed-in <dump> --work ID          # its own sign-in question, answered
    python3 tools/computer.py signin-wait <dump> --work ID [--every S]   # wait, then say how to look
    python3 tools/computer.py signin-seen <dump> --work ID --url A --title T  # the feed, just now
    python3 tools/computer.py measure <dump> --work ID --chat ID [--transcript FILE]
    python3 tools/computer.py check <dump> [--envs FILE]       # the sync's and the brief's lines
    python3 tools/computer.py trend [--days 7]
    python3 tools/computer.py memory                           # chat memory that disagrees with profile/, removed
    python3 tools/computer.py archivable <saved list>           # the app's earlier chats here to archive
    python3 tools/computer.py shell "<command>"                # does it run the same in zsh and bash?
    python3 tools/computer.py steps <id> [<dump>] [--envs FILE] [--folders FILE] [--page]
        # a screen's steps for the person's own computer: a Mac's, Windows' or Linux's

Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import statistics
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

# The heartbeat's record in the page's `chats`: one per computer, kept across its chats.
BEAT_PREFIX = "computer~"
# Seen this recently: Claude is open there now.
FRESH_S = 20 * 60
# Not seen for this long: the computer is off, or Claude is closed on it.
OFF_S = 2 * 3600
# Not seen for this long while it was set up: its chat, folder or task may have been deleted.
GONE_S = 7 * 24 * 3600
# A LinkedIn sign-in that held this long, between two looks, after one was lost: the browser
# keeps it now (cookies_seen).
SIGNIN_HELD_S = 20 * 3600
# Computer work waiting this long with nothing to start it puts one card on To do.
CARD_AFTER_S = 10 * 60
# A chat started on the computer is believed to be at work for this long (its claim's lease
# then says the rest): no second one is started for the same work meanwhile.
STARTED_S = 30 * 60
# A chat on the computer that found LinkedIn signed out opens the sign-in page in Claude's
# browser, puts the Sign in to LinkedIn card on the page and looks again by itself for this
# long, carrying on the moment they are signed in (`signin-wait`). Meanwhile it is at work,
# never put away; after it, it ends, and a fresh one carries on once they sign in. Stopped at
# once, the job was parked and its chat put away the minute LinkedIn was found signed out,
# and a sign-in made then started nothing for half an hour (the maintainer, 2026-11-10).
SIGNIN_WAIT_S = 15 * 60
# One look every three minutes, each one command that reads the work item afresh and the
# sign-in tab's address (`signin-wait --url`): a look a minute, three calls each at the chat's
# full context, was up to 45 calls, and it read the copy of the page taken before the wait, so
# a sign-in made on the page or a Stop tapped there was never seen (the efficiency audit,
# 2026-11-10, E-10).
SIGNIN_LOOK_S = 3 * 60
# Each look is made afresh after the wait, never from an address read before it: a chat passed
# the same login address, read once before the person signed in, to every wait, and the sign-in
# tab itself never moves on from the login page when they sign in another way, so it looked for
# half an hour at a sign-in already made (the maintainer's Mac, 2026-11-12). So the wait only
# waits (`signin-wait`), and the look after it opens LinkedIn's feed in Claude's browser and
# judges what loads (`signin-seen`): anything but a sign-in or check page is signed in.
FEED_URL = "https://www.linkedin.com/feed/"
SIGNIN_LOOK = ("ArtifactData query, url {url}, collection work, out_dir \"$D\", limit 1000 "
               "(the item as the page holds it now), then python3 tools/computer.py signin-wait "
               "\"$D\" --work {wid}, as a Bash call with timeout 240000 (it waits three minutes, "
               "then says how to look)")
SIGNIN_SEEN = ("open " + FEED_URL + " in Claude's browser (navigate a tab of yours there, or "
               "reload it there, never a tab the person is using), wait for it to load, read "
               "its address and title as they are now (tabs_context), then python3 "
               "tools/computer.py signin-seen \"$D\" --work {wid} --url \"<that address>\" "
               "--title \"<that title>\"")
# The name of every chat the app starts on the computer: recognisable, and put away by Claude.
# The app's name, then the job, and no computer's name, so it reads the same on a Mac, Windows
# or Linux (issue #289); "Job search · <job> · <computer>" before, which APP_CHAT still knows.
SESSION_TITLE = "Last Job Search \u00b7 {job}"
# The scheduled task on the computer that takes waiting work while no cloud chat is awake
# (claude_surfaces: routines-local): a fresh chat each run, in the copy's folder, in Auto. It
# is the fallback, not the way: a chat started from the cloud takes work within a minute, so
# the task runs hourly, and a run with nothing waiting stops at its first step, costing little.
TASK_NAME = "job-search-computer"
TASK_EVERY_MIN = 60
TASK_PROMPT = ("Take the work waiting for this computer on my job search page: run python3 "
               "tools/computer.py task-check and do exactly what it prints. With nothing "
               "waiting it stops at its second step, saying nothing.")
RUNS_FILE = ("documents", "computer_runs.json")
RUNS_KEEP_DAYS = 90
BROWSER = ("shown", "hidden", "none")
LINKEDIN = ("in", "out", "unknown")
COOKIES = ("on", "off", "unknown")
READS = ("ok", "stopped", "none")

# The one chat that starts Claude on the person's computer (`starter`, below), by its name in
# their list of chats: the page names it wherever the person has to do something in it.
# "Last Job Search · <what it is for>" like the app's other chats (issue #289); it was missed
# then, and kept its old name beside the renamed ones in the person's list. One made under the
# old name keeps it until the daily tidy-up renames it (tidy.new_name), or for good where that
# rename was refused, so the page names each by the name it has (starter_title), never by one
# it may not have.
STARTER_TITLE = "Last Job Search \u00b7 Computer link"
OLD_STARTER_TITLE = "Job search: starts chats on your computer"
# Every name a starter was made under before this one, each renamed by the daily tidy-up: the
# one before #289, and "Last Job Search · Starts chats on your computer" (#345), which was cut
# off in the person's list of chats (the maintainer, 2026-11-18: "clearly too long").
OLD_STARTER_TITLES = (OLD_STARTER_TITLE, "Last Job Search \u00b7 Starts chats on your computer")

# What the person sees: one line a state, and at most one action (templates/app/DESIGN.md).
# The steps of an action come from tools/claude_surfaces.json, never written here.
SAY = {
    "ready": "Your computer is ready: Claude reads LinkedIn there when it needs to.",
    "working": "Claude is reading LinkedIn on your computer now.",
    # Nothing starts the work by itself when Claude opens there: the person's next use of the
    # page rings it (catchUp, Start it now), or the brief. "This starts by itself" left a read
    # waiting 16 hours for nothing (the maintainer, 2026-11-11, local review 2).
    "off": ("Your computer is off or Claude isn't open on it: open Claude there, and work for "
            "it starts the next time you use this page."),
    "gone": ("Claude hasn't been able to start on your computer for a week: set it up again "
             "once, and work for it starts the next time you use this page."),
    "signed_out": "LinkedIn is signed out in Claude's browser on your computer: sign in there once.",
    "signed_out_lost": ("LinkedIn signed out in Claude's browser on your computer: sign in again "
                        "and keep the sign-in this time."),
    # Said by its effect, never a cause nobody measured: no chat sees the app quit (the local
    # review, 2026-11-11, 5).
    "forgets": ("Claude's browser on your computer did not keep your LinkedIn sign-in: keep "
                "its sign-in once."),
    "keep_signin": ("LinkedIn signed out again in Claude's browser on your computer: keep the "
                    "sign-in there once, then sign in again."),
    # What LinkedIn did (a check, or a sign-out mid-read), never a cause nobody measured: a
    # sign-in that did not last was said as "LinkedIn asked Claude to slow down" (the local
    # review, 2026-11-11, 5).
    "paused": "LinkedIn stopped Claude's reading for today: it starts again tomorrow, by itself.",
    "no_bridge": "Claude can't start on your computer yet: switch it on once in the Claude app there.",
    "not_set_up": "Claude doesn't use your computer yet. Set it up once to read LinkedIn profiles there.",
    "no_computer": "No computer for this: paste each person's profile on their card instead.",
    "signin_unsure": ("You signed in to LinkedIn on your page; Claude checks the browser on your "
                      "computer the next time it reads there."),
    "starter_waits": ("Claude's chat that starts work on your computer is waiting for you: open "
                      "it in the Claude app and approve what it asks, once."),
    "starter_silent": ("Claude's chat that starts work on your computer isn't answering: open it "
                       "in the Claude app once."),
    # Rung twice with no turn since (starter_unanswering): said plainly, never "Starting".
    # Nothing for the person to do: the route looks at it and starts a fresh one.
    "starter_unanswered": ("Claude's chat that starts work on your computer isn't answering: "
                           "Claude looks at it, and starts a new one if it has to, the next "
                           "time you use this page."),
    # The starter's own word that it waits on the person (starter_asks): one thing, the chat
    # named, said the same on the work's line and its To do card. "There's now a card on your
    # page" was said in that chat while To do showed nothing and the work's line said the
    # computer was off (the maintainer's Mac, 2026-11-12).
    # The Allow first, then the mode: Claude clears the chat's Auto when Allow is tapped, so
    # both are asked at once, and only the mode once the Allow is given.
    # `{title}`: the chat's name as it is in the person's list (starter_title).
    "starter_allow": ("Claude needs your OK once: open the chat “{title}”, tap Allow, then "
                      "switch it to Accept edits and back to Auto."),
    # Its mode is a setting, never a question: "Claude needs your OK" sent the person looking
    # through their chats for a question that was never there, for two days (issue #275).
    "starter_mode": ("Waiting for you to switch the chat “{title}” back to Auto: a setting in "
                     "that chat, so nothing pops up there."),
    # A starter being made, or rung for work and not yet back (starter_starting): the computer
    # is never said to be off meanwhile (the maintainer's Mac, 2026-11-12). `{where}`: "your
    # Mac", by the computer's own name.
    "starting_chat": "Starting on {where}.",
    # Connected, but in no folder that holds the copy (local review 8): the folder is added once.
    "no_folder": ("Claude can start on your computer, but not in the folder that holds your job "
                  "search: add that folder once in the Claude app there."),
    # A chat started there that has not come yet: the computer asleep, or Claude closed there
    # (local review 9). Said on the row beside Ready, never "reading now".
    "starting": ("Claude has started a chat on your computer: it begins once your computer is "
                 "awake with Claude open there."),
    # The list of computers asked of the chat that started this one and not answered yet: the
    # page draws no row for it (nothing for the person to do), and never says off.
    "checking": "Claude is checking that your computer is on before it starts there.",
}
# The registry entry whose steps each action shows, and its button's words.
ACTION = {
    "off": None,
    "gone": ("remote-control-settings", "Set it up again"),
    "signed_out": ("browser-pane-stay-signed-in", "Sign in once"),
    "signed_out_lost": ("browser-pane-stay-signed-in", "Sign in again"),
    "forgets": ("browser-pane-stay-signed-in", "Stay signed in"),
    "keep_signin": ("browser-pane-keep-cookies", "Keep the sign-in"),
    "no_bridge": ("remote-control-settings", "Switch it on"),
    "not_set_up": ("remote-control-settings", "Set it up"),
    "starter_waits": None,
    "starter_silent": None,
    "starter_unanswered": None,
    "starter_allow": ("computer-allow", "Allow it"),
    "starter_mode": ("computer-auto-again", "Switch it back to Auto"),
    "starting_chat": None,
    "signin_unsure": None,
    "checking": None,
    "starting": None,
    "no_folder": ("remote-control-settings", "Add the folder"),
}
# The To do card's words: one plain sentence naming the work that waits and what it waits
# for, then its one step. "Waiting for your computer: LinkedIn is signed out in Claude's
# browser on your computer: sign in there once." said "your computer" twice, had two colons and
# never said what was waiting (the screen review, 2026-11-09).
WAITING_SAY = {
    "off": "{what} until Claude is open on your computer. Open Claude there, and it starts the "
           "next time you use this page.",
    "gone": "{what} because Claude has not started on your computer for a week. Set it up "
            "again once.",
    "signed_out": "{what} until you sign in to LinkedIn once in Claude's browser, in the Claude "
                  "app on your computer. The steps are below.",
    "signed_out_lost": "{what} because LinkedIn signed out in Claude's browser. Sign in again, "
                       "and keep the sign-in this time.",
    "forgets": "{what} because Claude's browser did not keep your LinkedIn sign-in. Keep the "
               "sign-in once.",
    "keep_signin": "{what} because LinkedIn signed out again in Claude's browser. First keep "
                   "the sign-in there once, so your next one lasts.",
    "no_bridge": "{what} until Claude is switched on for your computer. Switch it on once in "
                 "the Claude app there.",
    "not_set_up": "{what} until Claude is set up on your computer. Set it up once.",
    "starter_waits": "{what} until you approve one step in the chat “{title}” in the Claude "
                     "app. Open it from here and approve what it asks.",
    "starter_silent": "{what} because Claude's chat that starts work on your computer is not "
                      "answering. Open that chat in the Claude app once.",
    "starter_allow": "{what} until you give Claude your OK once, in the chat “{title}”. Open "
                     "it from here and do the steps below.",
    "starter_mode": "{what} until the chat “{title}” is back in Auto, which Claude needs to "
                    "start chats on your computer, and nothing pops up to ask you, since it is a "
                    "setting in that chat. Open it from here and do the steps below.",
    "no_folder": "{what} until Claude can start in the folder that holds your job search. Add "
                 "the folder {folder} once in the Claude app on your computer.",
}
# Where the card's one step is a page LinkedIn opens in Claude's own browser, it is on the
# card's face, as the LinkedIn setup card's is (tools/app_setup.py outside_item).
LINKEDIN_LOGIN = {"label": "Open LinkedIn", "url": "https://www.linkedin.com/login"}
# What every chat doing computer work is told of LinkedIn signed out, the steps `next` prints
# and the prompt of a chat started there alike: one card on the person's page, the read left
# waiting on it for their Done, and nothing of it in the chat. "Never parking the job" and
# "never queue a profile for the page" read as keep it here: a chat on a Mac wrote the
# sign-in's steps in its own conversation and kept the job there, "rather than parking it on
# your page" (the maintainer, 2026-11-11).
SIGNED_OUT_ON_PAGE = (
    "LinkedIn signed out (now, or at any profile later) goes on their page, and only there: "
    "do what reading.py prints for it, which opens LinkedIn's sign-in page in this chat's own "
    "browser with its panel up (a sign-in beside their page does not reach it) and puts one "
    "Sign in to LinkedIn card on their To do, which names this chat and says how to open it "
    "in the Claude app on this computer "
    "(python3 tools/app.py done \"$D\" --work <its id> --chat <your id> --kind computer --signin "
    "linkedin --question \"LinkedIn is signed out in Claude's browser.\") and leaves the read "
    "waiting on that card, queued for their Done there or their sign-in in this chat, either of "
    "which sends it on. Never write the sign-in, its steps or any question about it in this "
    "chat, and never keep the job in this conversation instead of on their page.")


# LinkedIn signed out where a chat on the computer reads: the sign-in is made in that chat's own
# browser, which it has opened on LinkedIn's sign-in page with its browser panel up, and the
# card names that chat. Signed in in the browser beside the page, the person was
# still signed out in the chat on their Mac, twice, and signed in again there (the maintainer,
# 2026-11-12): the two are treated as separate, and no LinkedIn link is offered anywhere else.
#
# That chat is named, never linked: its claude.ai link opens a view of it whose browser is not
# available (claude_surfaces `computer-chat-signin`), so "tap Open the chat" led to a sign-in
# that could not happen; opened from the list of chats in the Claude app on the computer, the
# same chat had its browser and the sign-in worked (issues 285 and 286, 2026-11-16). No link
# opens a chat in the desktop app (`deep-links`). The steps are the registry's (SIGNIN_STEPS),
# keeping the sign-in among them, so one card asks for the sign-in and for keeping it.
SIGNIN_IN_CHAT_TITLE = "Sign in to LinkedIn once, in the chat on {where}"
SIGNIN_IN_CHAT = ("Sign in to LinkedIn once, in the chat{chat} on {where}. Open that chat from "
                  "the list of chats in the Claude app there: a link to it opens it without "
                  "Claude's browser. Being signed in beside your page does not count.")
# Kept for a person's own tests that name it: the card has no such button any more.
OPEN_THE_CHAT = "Open the chat"
# The card's one button, the work's own and the computer's alike (the page's signinBox).
SIGNED_IN_LABEL = "I've signed in"
# The registry entry whose page steps the card shows, for the computer's own system.
SIGNIN_STEPS = "computer-chat-signin"


def signin_in_chat(computer: str, chat_title: str = "") -> str:
    """The words for a sign-in in the chat on the person's computer, by its own name and the
    chat's, as their list of chats shows it (chat_title)."""
    title = " ".join(str(chat_title or "").split())
    return SIGNIN_IN_CHAT.format(where=_yours(computer, start=False),
                                 chat=f" “{title}”" if title else "")


def signin_steps(system: str = "") -> list:
    """The numbered page steps of a sign-in in the chat on the computer, for its own system
    (darwin, win32, linux; "" says all three)."""
    import claude_surfaces
    eid = claude_surfaces.for_system(SIGNIN_STEPS, system)
    return [ln for ln in claude_surfaces.steps(eid, page=True) if ln[:1].isdigit()]


def chat_title(db: dict, chat: str) -> str:
    """The title a chat the app started on the computer was given (SESSION_TITLE), from the
    work it was started for, or "" where it is not known. A chat that took more work after
    its first (`own`: it claimed it) keeps the first one's title."""
    for doc in (db.get("work") or {}).values():
        d = (doc or {}).get("data") or {}
        for s in [d.get("computer_session")] + list(d.get("computer_earlier") or []):
            if isinstance(s, dict) and s.get("id") == chat and not s.get("own") \
                    and s.get("computer"):
                return session_title(d.get("title") or d.get("kind"), s["computer"])
    return ""


def signin_cards_to_renew(db: dict) -> list:
    """(work id, its version, its `needs` made again) for each piece of work waiting on a
    LinkedIn sign-in in a chat on the computer whose card was written before it named that
    chat (no `steps`): its words said "tap Open the chat" over a button the page no longer
    draws, and that button opened the chat without its browser (issues 285 and 286). Made
    again once, by the update itself (app.py self_fixes): a card with steps is never
    rewritten, so a view run again writes nothing more."""
    out = []
    system = system_seen(db)
    for wid, doc in sorted((db.get("work") or {}).items()):
        d = (doc or {}).get("data") or {}
        needs = d.get("needs") if isinstance(d.get("needs"), dict) else {}
        chat = str(needs.get("chat") or "")
        if not waits_on_signin(d) or not re.fullmatch(r"session_[\w-]+", chat) \
                or "steps" in needs:
            continue
        sess = d.get("computer_session") if isinstance(d.get("computer_session"), dict) else {}
        where = str(sess.get("computer") or "") if sess.get("id") == chat else ""
        out.append((wid, (doc or {}).get("version"),
                    dict(needs, say=signin_in_chat(where, chat_title(db, chat)),
                         steps=signin_steps(system))))
    return out


def waiting_words(titles: list) -> str:
    """'“People at Harbourline Bank” waits', '“...” and 2 more wait', or
    'Your LinkedIn work waits' where the work has no title."""
    first = next((t for t in titles if t), "")
    if not first:
        return ("Your LinkedIn work waits" if len(titles) < 2 else
                f"{len(titles)} pieces of LinkedIn work wait")
    more = len(titles) - 1
    return f"“{first}” waits" if not more else f"“{first}” and {more} more wait"


def _stamp(t: dt.datetime) -> str:
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _time(s) -> dt.datetime | None:
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def _now(given: str | None = None) -> dt.datetime:
    return _time(given) if given else dt.datetime.now(dt.timezone.utc)


def _plain_name(name: str) -> str:
    """A computer's name as the person calls it: "Mac" from a bridge's "Mac:Documents:4ba6"."""
    name = " ".join(str(name or "").split())
    return (name.split(":")[0].strip() or name)[:40] or "your computer"


def _yours(computer: str, start: bool = True) -> str:
    """"Your Mac", or "Your computer" where it has no name: never "your your computer" (the
    review of 4.15.1, finding 7)."""
    name = _plain_name(computer)
    where = name if name == "your computer" else "your " + name
    return where[:1].upper() + where[1:] if start else where


def runs_there(computer: str) -> str:
    """Said up front where a chat is started on the person's computer for a job: the route's
    line and the step its work card shows while it runs (the maintainer, 2026-11-10: a chat
    appeared on the computer with nothing on the page saying so). Never that they can delete
    it: the person was left to tidy up, and the starter repeated it (issue #278); Claude puts its
    chats away, or keeps one as the computer's own chat."""
    where = _yours(computer, start=False)
    return f"This runs in a chat on {where}, which Claude looks after."


# ------------------------------------------------------------------ the computer starter

# A cloud chat's own page, by its `session_` id (app_listen.this_chat).
CHAT_URL = "https://claude.ai/code/"

# The one chat that holds the computer approval (confirm_repository_trust) and does nothing but
# start the chats on the person's computer and put them away. Approving ties a chat to the
# person's own devices for good: from then on no chat could archive it, itself included, no
# scheduled task could fire into it and no other chat's message reached it. When the page's
# helper held it, every daily hand-over left an old "Job search page (finishing up)" chat in
# the sidebar for the person to delete by hand (the maintainer, 2026-11-10). So the helpers
# never approve: they stay ordinary chats, carry the work, and archive themselves.
#
# Nothing a person taps rings it, and no chat may message it, so it is woken the one way
# that needs nobody's approval: it publishes a tiny page of its own (the bell) and watches
# it, and any chat that has computer work for it republishes the bell ("this session is
# woken with a new turn when the watched artifact is republished elsewhere": the Artifact
# watch). Its record is the page's `meta/computer_starter`: {chat, bell, made_at, rung_at,
# title}; `title`, the name it was made with, is kept since the name changed, so a record
# without one is a starter made under OLD_STARTER_TITLE.
STARTER_DOC = ("meta", "computer_starter")
# STARTER_TITLE: the chat's name, above with what the person is told (SAY).
# A starter asked for and not ready (no bell yet) this long: made again.
STARTER_WAIT_S = 30 * 60
# A ring answered by nothing this long is rung again.
RING_S = 10 * 60
BELL_TITLE = "Job search computer bell"
# Rung this many times in a row with nothing answering (no chat started or put away since,
# no wake of its own): it is looked at with get_session before it is rung again. Rung for good,
# a starter the person had deleted, or one waiting on their approval in a chat they never
# open, left the work "ready" on the page with the bell ringing every ten minutes (the builder
# audit, 2026-11-10, CC-6). Looked at alive this many times and still not answering: a new one
# is made (starter_seen), never the person asked to open a chat.
STARTER_SILENT_RINGS = 2
STARTER_SILENT_CHECKS = 2
# What get_session says of a starter that is no more: made again. Waiting on the person (an
# approval card): never made again, the card asks them instead (CC-14).
STARTER_GONE = ("gone", "archived", "deleted", "not_found", "not found", "missing")
STARTER_BLOCKED = ("blocked", "waiting", "needs_approval", "requires_action")


def starter(db: dict) -> dict:
    """The computer starter's record on the page, or {}."""
    doc = ((db.get(STARTER_DOC[0]) or {}).get(STARTER_DOC[1]) or {})
    return dict(doc.get("data") or {}) if isinstance(doc, dict) else {}


def chat_names() -> dict:
    """{chat id: name} the daily tidy-up renamed the app's chats to, a rename that was refused
    left out (tidy.renamed): read from the person's own record, so {} where there is none."""
    try:
        import tidy
        return tidy.renamed(made=True)
    except Exception:  # noqa: BLE001  no record of the tidy-up here: nothing renamed
        return {}


def starter_title(rec: dict, names: dict | None = None) -> str:
    """The name the starter `rec` ({chat, title}) has in the person's list of chats: the one
    the tidy-up renamed it to (`names`, else chat_names()), else the one it was made with,
    else OLD_STARTER_TITLE for one made before the name changed. Told to open "Job search:
    starts chats on your computer" while it was still called that, the person found it; told
    a name it did not have yet, they would not."""
    chat = str((rec or {}).get("chat") or "")
    names = chat_names() if names is None else names
    return str((names or {}).get(chat) or (rec or {}).get("title") or OLD_STARTER_TITLE)


def old_starter(rec: dict, names: dict | None = None) -> dict | None:
    """The starter a newer one replaced ({"chat", "at", "title"}: `title`, its name in the
    person's list, starter_title), from the starter's own record, or None. It holds the
    person's OK to use their computer, so no chat may archive it (archive_session: "only
    accepts requests made from one of its owner's trusted devices", tried on the maintainer's,
    2026-11-16): it stayed in their chat list for good, and their page asks them once instead
    (app_model, the old-chat card)."""
    gone = (rec or {}).get("gone") or {}
    chat = str(gone.get("chat") or "")
    if not chat or chat == str((rec or {}).get("chat") or ""):
        return None
    return {"chat": chat, "at": str(gone.get("at") or ""), "title": starter_title(gone, names)}


OLD_STARTER_SAID = "old-chat:"     # said_once key, with the chat's id: archived, by their word


def starters_to_archive(db: dict, now: dt.datetime, names: dict | None = None) -> list[dict]:
    """The starter chats only the person can archive, each {"chat", "at", "title", "why"}: the
    one a newer starter replaced (old_starter, why "replaced"), and the starter on record
    itself while the computer's own chat answers (why "unneeded"): that chat takes the
    computer's work, lands nothing it needs and puts its own finished chats away, so the
    starter is never rung while it lives, and where it goes after all a new starter is made
    on demand (_starter_route). Read afresh at every drawing of the page, so an install of
    4.20.0 or before, with both chats, is asked once at its first drawing after the update,
    and one whose own chat stops answering is asked nothing more (the maintainer,
    2026-12-10)."""
    rec = starter(db)
    names = chat_names() if names is None else names
    out = []
    old = old_starter(rec, names)
    if old:
        out.append(dict(old, why="replaced"))
    chat = str(rec.get("chat") or "")
    if chat and listener_live(db, now) and listener_answered_lately(db, now) \
            and not starter_asks(db):
        at = rec.get("made_at") or rec.get("ready_at") or ""
        out.append({"chat": chat, "at": str(at or ""), "title": starter_title(rec, names),
                    "why": "unneeded"})
    return out


# The computer's own chat counts as there for the "no longer needed" card only once it answered
# or became ready this recently: listener_live holds a listener never rung however old, so the
# card could ask someone to archive the starter while the computer's chat was long gone (the
# review of the one-chat work, 2026-12-10).
LISTENER_ANSWERED_S = 7 * 24 * 3600


def listener_answered_lately(db: dict, now: dt.datetime) -> bool:
    """Did the computer's own chat answer (answered_at) or become ready (ready_at) within
    LISTENER_ANSWERED_S?"""
    rec = listener(db)
    return any(t and 0 <= (now - t).total_seconds() < LISTENER_ANSWERED_S
               for t in (_time(rec.get("answered_at")), _time(rec.get("ready_at"))))


def gone_chats(db: dict) -> set:
    """The chats the starter's record says are no more (its `gone`, starter_seen: deleted,
    archived, or silent and made again), and the current starter never: a card never offers
    to open one of them."""
    rec = starter(db)
    gone = rec.get("gone") if isinstance(rec.get("gone"), dict) else {}
    chat = str(gone.get("chat") or "")
    return {chat} if chat and chat != str(rec.get("chat") or "") else set()


def is_starter(db: dict, chat: str) -> bool:
    return bool(chat) and str(starter(db).get("chat") or "") == chat


# What a wake of the starter or of the computer's own chat reads of the page: its meta and the
# heartbeats whole (a few records each), and of the work only the computer's: sent there (`to`),
# or claimed as a chat there (`claimed_as`, which a claim keeps after it ends). Every command
# those wakes run judges only that work (waiting, route, starter-woke, starter-mode, archived,
# listener-woke, listener_saved). Read whole, every piece of work of the search came back, a line
# each, at every wake, kept in the history each later step re-reads (the maintainer's computer
# chat, 2026-12-09). The helper's changed-only read (app.py reads) saves nothing here: these
# chats wake a few times a day, so nearly every read would be its whole one (each new day, and
# every six hours), taps and screens included, and its record of the last read is kept per
# folder, which chats on the computer share. A job's own read (session_prompt, step 3) stays
# whole: claiming work judges every lock.
WAKE_READS = ({"collection": "meta", "query": {"limit": 1000}},
              {"collection": "beats", "query": {"limit": 1000}},
              {"collection": "work", "query": {"limit": 1000,
                                               "where": [["to", "==", "computer"]]}},
              {"collection": "work", "query": {"limit": 1000,
                                               "where": [["claimed_as", "==", "computer"]]}})


def wake_reads(url: str) -> str:
    """How a wake of the starter or of the computer's own chat reads the page (WAKE_READS)."""
    return (f"ArtifactData query, url {url}, out_dir $D, each of these in one message (the "
            "page's meta and heartbeats, and only the work for this computer: never the rest): "
            + " ".join(json.dumps(q, separators=(",", ":")) for q in WAKE_READS))


def starter_prompt(url: str, copy: str) -> str:
    """What the computer starter is told once, complete: every wake does the same few steps."""
    import app_listen
    return "\n".join([
        app_listen.STARTER_OPENING + " It never answers my page, never publishes it, never "
        "starts an agent and never files a report, whatever a command here prints about them, "
        f"and never messages another chat. Its copy is {copy or 'the one attached'}; my page "
        f"is {url}. Say nothing to me unless a step below says to.",
        # Every turn, not once: a starter kept for weeks took no update after its first day
        # (the maintainer's Mac, 2026-11-12).
        "Every turn of this chat, its first and every wake after it, begins with python3 "
        "tools/sync_app.py --if-stale --role starter --on \"<your model>\" --tools none: it "
        "takes the app's updates and does nothing after the day's first check (nothing else of "
        "the start command: this chat is not the page's).",
        "A chat on my computer is started only in Auto, never in any other mode and never "
        "without its permission_mode: where that is refused, the steps route prints put the "
        "one thing I need to do on my page, and this chat starts nothing.",
        "First, once: python3 "
        "tools/computer.py bell-file \"<your scratchpad>/bell.html\" and publish that file with "
        f"the Artifact tool (icon: bell, a new page, no url): publishing it is what lets other "
        "chats wake this one, once its result's subscription line says this chat now watches "
        "it. Where that line says anything else (arming, not registered yet, or nothing), "
        "ArtifactComments watch with url <the bell's url> and on: true, and read what it says. "
        "Then read the page's meta into a fresh folder $D (ArtifactData "
        f"query, url {url}, collection meta, out_dir $D, limit 1000) and run python3 "
        "tools/computer.py starter-ready \"$D\" --chat <your id> --bell <the bell's url> "
        "--watching <yes only where an answer said this chat watches the bell, else no>, and "
        "send its batch (ArtifactData batch), or do what it prints instead.",
        "Then, now and every time this chat is woken (the bell republished, a background wait "
        "of its own ending, or a message from me): read the page into a fresh folder $D, "
        + wake_reads(url) + ". python3 "
        "tools/computer.py starter-woke \"$D\" and send its batch (it says this chat answered); "
        "where it prints a `then`, do that too, before anything below: it reads this chat's "
        "own mode, which decides whether this wake starts anything. python3 "
        "tools/computer.py waiting \"$D\": under `finished`, "
        "archive_session each session (get_session on it first: archived already, it is done, "
        "never archived again), then python3 tools/computer.py archived \"$D\" --work "
        "<its id> --session <its session> and send the batch, whatever archive_session answered (not found or already "
        "archived count as put away: unrecorded, it was rung for again at every wake), except "
        "a refusal because that chat is still at work: then the same command with --refused, "
        "and it is asked again later; then python3 tools/land.py in the background "
        "(run_in_background) and the GitHub calls it prints: it brings the work the chat on "
        "the computer saved to master, which no chat there may merge. Under `queued`: list_environments, saved to a file, then "
        "python3 tools/computer.py route \"$D\" --chat <your id> --envs <that file> --tools "
        "\"<this chat's tool names, comma separated>\", and do what it prints: its batches "
        "first, then a `call` exactly as printed, then its `then`. Then end the turn with "
        "nothing said.",
        # The person opens this chat only to switch its mode, and asked it about the chats in
        # their list: it said one was closed and that the other could be deleted, leaving the
        # tidying to them (issue #278).
        "Where I write in this chat, answer plainly and briefly, only about what this chat does "
        "(where a command here gives the words, those words); never tell me to delete, archive "
        "or close a chat, and never say one was closed: Claude puts away the chats it no longer "
        "needs by itself.",
    ])


# The page's data tools a chat the app starts is given pre-approved, as app.py CHILD_TOOLS.
STARTER_TOOLS = ("ArtifactData", "ArtifactComments")
# A chat on the computer is started in Auto or not at all. Told, as every other chat the app
# starts, to make it again without permission_mode where Auto was refused, the starter (left in
# Accept edits) started one anyway, and it came up on the Mac in Manual and stopped on a
# permission box at its first command (the maintainer's Mac, 2026-11-12). Its own mode is what
# the person changes, asked on their page (starter_waits), never in this chat.
COMPUTER_MODE_REFUSED = (
    " Only in Auto: never make it in any other mode or without permission_mode. Refused because "
    "of its permission_mode where the refusal says this chat (the parent) is not in auto mode: "
    "start nothing, python3 tools/computer.py starter-waits <dump> --on mode and send its batch "
    "(their page asks them, on one card with this chat's link, to switch it to Accept edits and "
    "back to Auto), say nothing about it here and wait for nothing: it is made again, in Auto, "
    "at a later wake. Refused because of its permission_mode for any other reason: start "
    "nothing, and it is tried again at a later wake.")


def starter_call(url: str, copy: str, owner: str, name: str) -> dict:
    """The create_session that makes the computer starter, from the person's copy (in the
    maintainer's own, with the app attached as well: app_bug.attach_app, issue 318)."""
    import app_bug
    import app_listen
    return app_bug.attach_app({
        "title": STARTER_TITLE, "prompt": starter_prompt(url, copy),
        "source_url": f"https://github.com/{owner}/{name}",
        "extra_allowed_tools": list(STARTER_TOOLS),
        "permission_mode": app_listen.SESSION_MODE})


def bell_html(now: dt.datetime, of: str = "starter") -> str:
    """The bell page: a few plain words, and the moment it was rung, so each publish differs.
    `of`: "starter", the computer starter's, or "listener", the computer's own chat's."""
    title, words = ((LISTENER_BELL_TITLE, "the chat on your computer that does your job "
                     "search's LinkedIn work") if of == "listener" else
                    (BELL_TITLE, "the chat that starts Claude on your computer for your job "
                     "search"))
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport"
            "\" content=\"width=device-width,initial-scale=1\"><title>" + title + "</title>"
            "<style>:root{--bg:#fbfaf7;--fg:#2b2a27}@media (prefers-color-scheme:dark){:root:not("
            "[data-theme=\"light\"]){--bg:#1c1b19;--fg:#ecebe6}}:root[data-theme=\"dark\"]{--bg:"
            "#1c1b19;--fg:#ecebe6}body{background:var(--bg);color:var(--fg);font:16px/1.5 "
            "system-ui,sans-serif;margin:0;padding:24px 16px}</style></head><body><p>This page "
            "wakes " + words + ". Nothing to do here.</p><p><small>" + _stamp(now) +
            "</small></p></body></html>\n")


def write_bell(path: str, now: dt.datetime, of: str = "starter") -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(bell_html(now, of))
    return path


def _starter_set(db: dict, fields: dict, out_dir: str, dump_dir: str = "",
                 label: str = "starter", key: tuple = STARTER_DOC) -> list[str]:
    import page_db
    doc = (db.get(key[0]) or {}).get(key[1])
    w = page_db.Writes(out_dir)
    if doc:
        w.add("update", *key, fields, if_version=doc.get("version"))
        new = dict(doc.get("data") or {}, **fields)
    else:
        w.add("set", *key, fields)
        new = dict(fields)
    if dump_dir:
        page_db._keep_dump(dump_dir, *key, new,
                           int((doc or {}).get("version") or 0) + 1)
    return w.save(label)


def starter_made(db: dict, session: str, now: dt.datetime, out_dir: str,
                 dump_dir: str = "") -> list[str]:
    """A new computer starter was asked for (starter_call, under STARTER_TITLE): kept, with no
    bell yet, and the name it was made with, which the page calls it by (starter_title). One
    made in the place of a starter still on record (grown too long: renew_at) puts that one
    down as gone, as starter_seen does, so the page asks the person once to archive it
    (old_starter), and nothing of its rings, looks or asks is taken for the new one's."""
    rec = starter(db)
    at = _stamp(now)
    fields = {"chat": session, "bell": "", "made_at": at, "rung_at": None,
              "title": STARTER_TITLE}
    old = str(rec.get("chat") or "")
    if old and old != session:
        named = {"title": rec["title"]} if rec.get("title") else {}
        fields.update({"rings": 0, "silent": 0, "waits_on_person": None, "checked_at": None,
                       "waits_for": None, "asks_at": None, "renew_at": None,
                       "renew_tokens": None,
                       "gone": {"chat": old, "at": at,
                                "why": "renew" if rec.get("renew_at") else "replaced",
                                **named}})
    return _starter_set(db, fields, out_dir, dump_dir)


def starter_ready(db: dict, chat: str, bell: str, now: dt.datetime, out_dir: str,
                  dump_dir: str = "", watching: str = "") -> list[str]:
    """The starter published its bell and watches it: any chat can wake it now. `watching`:
    "yes", what an answer said of its watch on the bell (a starter made before it was asked
    passes nothing); "no" records nothing (the CLI says to look again: STARTER_WATCH_AGAIN)."""
    if watching == "no":
        return []
    fields = {"chat": chat, "bell": bell, "ready_at": _stamp(now)}
    if watching == "yes":
        fields["watched_at"] = _stamp(now)
    return _starter_set(db, fields, out_dir, dump_dir)


# Its bell kept as live only once a tool's answer said this chat watches it. A starter whose
# publish said its watch was "arming in the background, not registered yet" was recorded as
# ready, and rung for weeks with no turn ever coming (the maintainer's cloud chat audit,
# 2026-12-09). Not confirmed, nothing is recorded: the chats that need it see a starter made and
# never ready, look at it, and start a fresh one (_starter_route).
STARTER_WATCH_AGAIN = (
    "again: nothing recorded, since no answer said this chat watches its bell, and a ring would "
    "not wake it. ArtifactComments watch with url {bell} and on: true, then run this again with "
    "--watching yes only where that answer says this chat watches the bell. Still not: end the "
    "turn, saying nothing; the chats that need this one look at it and start a fresh one.")


def bell_trusted(db: dict) -> bool:
    """Is the starter's bell to be rung: its watch confirmed (`watched_at`, starter_ready
    --watching yes), or, for one recorded before that was asked, a chat it started on the
    computer since it was ready, a ring it woke for after it, or no ring since it was ready at
    all (rung once, to see)? A starter recorded with a bell and nothing more (4.20.0 and before)
    was rung for weeks with no turn ever coming, and was made again only after two rings and two
    looks went unanswered; now one ring it never woke for has it looked at, as one made and
    never ready (_starter_route). Never rung, it is rung: looked at first, an idle starter that
    was never asked anything counted as silent, and someone set up on an older version with no
    computer job since lost a working starter to a new one, a new Allow and a card to archive
    the old (the review of the one-chat work, 2026-12-10)."""
    rec = starter(db)
    if not rec.get("bell"):
        return False
    if rec.get("watched_at"):
        return True
    ready_at = _time(rec.get("ready_at"))
    if ready_at is None or _started_since(db, ready_at):
        return True                  # no time to judge by (an older record): as it was
    woke, last = _time(rec.get("woke_at")), _time(rec.get("rung_at"))
    if last is None or last <= ready_at:
        return True                  # never rung since it was ready: rung once, to see
    return bool(woke and woke >= last)


def starter_put_away(db: dict) -> bool:
    """Did the person say they archived the starter on record (the old-chat card's Done,
    OLD_STARTER_SAID)? Then it is never rung again: where the computer needs a starter after
    all (its own chat gone), a new one is made."""
    chat = str(starter(db).get("chat") or "")
    if not chat:
        return False
    try:
        import app_setup
        return bool(app_setup.said_once().get(OLD_STARTER_SAID + chat))
    except Exception:  # noqa: BLE001  no record of what they said: as it was
        return False


def answered_since(db: dict, since: dt.datetime | None) -> bool:
    """Has the starter done anything since `since`: a chat started on the computer, or one put
    away (work's computer_session), or its own wake or bell. Read from what it writes anyway,
    so a starter made before this was known still answers."""
    if since is None:
        return False
    rec = starter(db)
    for k in ("woke_at", "ready_at"):
        t = _time(rec.get(k))
        if t and t >= since:
            return True
    for doc in (db.get("work") or {}).values():
        sess = ((doc or {}).get("data") or {}).get("computer_session")
        if not isinstance(sess, dict):
            continue
        for k in ("at", "archived_at"):
            t = _time(sess.get(k))
            if t and t >= since:
                return True
    return False


def unanswered(db: dict) -> int:
    """How many rings in a row the starter has not answered (0 once it has)."""
    rec = starter(db)
    if answered_since(db, _time(rec.get("rung_at"))):
        return 0
    return int(rec.get("rings") or 0)


def starter_stuck(db: dict) -> str:
    """"waits" (the starter is waiting on the person: get_session said so, and it has not
    answered since), "silent" (looked at alive STARTER_SILENT_CHECKS times and still not
    answering), or "" when nothing is known to be wrong with it."""
    rec = starter(db)
    if not rec.get("chat"):
        return ""
    if starter_asks(db):
        return "waits"
    checked = _time(rec.get("checked_at"))
    if answered_since(db, checked):
        return ""
    if rec.get("waits_on_person"):
        return "waits"
    if int(rec.get("silent") or 0) >= STARTER_SILENT_CHECKS:
        return "silent"
    return ""


# What the ringing chat is told when its ring follows one the starter never woke for.
RUNG_UNANSWERED = ("not answering: the chat that starts chats on the computer has not woken "
                   "since an earlier ring, so this ring is not counted as on its way. Send the "
                   "batch all the same and say nothing to the person: their page says it is not "
                   "answering, and the next chat that routes work for the computer looks at it "
                   "and starts a fresh one where it has to.")


def rung(db: dict, now: dt.datetime, out_dir: str, dump_dir: str = "") -> list[str]:
    """The bell was republished: kept, with how many rings in a row went unanswered."""
    rec = starter(db)
    rings = 1 if answered_since(db, _time(rec.get("rung_at"))) or not rec.get("rung_at") \
        else int(rec.get("rings") or 0) + 1
    return _starter_set(db, {"rung_at": _stamp(now), "rings": rings}, out_dir, dump_dir,
                        "starter-rung")


def starter_woke(db: dict, now: dt.datetime, out_dir: str, dump_dir: str = "",
                 size: int = 0) -> list[str]:
    """The starter was woken and is at work: no ring is unanswered, and nothing waits on the
    person for it. Its history `size` near the limit (starter_full): kept as due to be
    replaced (`renew_at`), which the next quiet ring does (_starter_route)."""
    rec = starter(db)
    fields = {"woke_at": _stamp(now), "rings": 0, "silent": 0, "waits_on_person": None}
    if starter_full(size) and not rec.get("renew_at"):
        fields.update(renew_at=_stamp(now), renew_tokens=int(size))
    return _starter_set(db, fields, out_dir, dump_dir, "starter-woke")


# What a starter replaced by a newer one does when it is woken all the same (its own look
# ending, or a message): nothing. Its wake would write the new one's record as answered.
STARTER_REPLACED = ("replaced: a newer chat starts the chats on this computer now. End the turn "
                    "now, saying nothing, and do nothing else of this wake.")


def starter_replaced(db: dict, chat: str) -> bool:
    """Is `chat` a starter a newer one replaced (the record's `gone`, and not the starter)?"""
    gone = starter(db).get("gone") or {}
    return bool(chat) and not is_starter(db, chat) and str(gone.get("chat") or "") == chat


# What the starter itself can be waiting on the person for (`starter-waits --on`): "allow", the
# one-time question "Let Claude use your computers and other sessions from here?" in that chat
# (confirm_repository_trust), and "mode", the chat not in Auto, so it may not start a chat on
# the computer in Auto. After the Allow the starter's own mode was lost while the app's screen
# still said Auto, and only switching it to another mode and back made it stick (the
# maintainer's Mac, 2026-11-12). Kept on the page's own record (`waits_for`, `asks_at`), which
# every drawing of the page reads (seen), never in a file of the starter's own copy: `app.py
# mode-refused` there wrote one that was never saved, and To do is drawn from the page's
# database and the drawing chat's own copy, so the card the starter promised never came.
STARTER_ASKS = ("allow", "mode")
# An Allow question this old with nothing since is asked again: the starter is rung, and its
# create_session meets the refusal again (a question dismissed, or a turn that died).
ALLOW_WAIT_S = STARTER_WAIT_S


def _started_since(db: dict, since: dt.datetime | None) -> bool:
    """Was a chat started on the computer (or one put away) after `since`?"""
    if since is None:
        return False
    for doc in (db.get("work") or {}).values():
        sess = ((doc or {}).get("data") or {}).get("computer_session")
        if not isinstance(sess, dict):
            continue
        for k in ("at", "archived_at"):
            t = _time(sess.get(k))
            if t and t > since:
                return True
    return False


def starter_asks(db: dict) -> str:
    """"allow" or "mode" while the starter said it waits on the person for it and no chat has
    been started on the computer since; "" otherwise. Its own wake (starter-woke) never clears
    it: only its word that it no longer waits (`--on none`) or a chat started there does."""
    rec = starter(db)
    on = str(rec.get("waits_for") or "")
    if not rec.get("chat") or on not in STARTER_ASKS:
        return ""
    return "" if _started_since(db, _time(rec.get("asks_at"))) else on


def starter_waits(db: dict, on: str, now: dt.datetime, out_dir: str,
                  dump_dir: str = "") -> list[str]:
    """The starter waits on the person (`on`: allow, mode), or no longer does (`none`): kept on
    the page's own record, so its To do card and the work's line say what to do."""
    if on not in STARTER_ASKS + ("none",):
        raise ValueError(f"--on is one of {', '.join(STARTER_ASKS + ('none',))}")
    fields = ({"waits_for": None, "asks_at": None} if on == "none" else
              {"waits_for": on, "asks_at": _stamp(now)})
    return _starter_set(db, fields, out_dir, dump_dir, "starter-waits")


# The starter's own mode, read afresh at every wake (get_session on itself) before it routes
# anything. Found only from a refused create_session, a starter whose worker restarted in the
# default mode left a read waiting two days, and the person was asked only once the work was
# already stuck (issues #277, #280). Read at the wake, the card is on their page at once, the
# starter starts nothing meanwhile, and while the card is new it looks again by itself every
# few minutes, so switching it back to Auto is all they do: no second visit, no message.
MODE_CARD_TITLE = "Switch one chat back to Auto"
MODE_OK = ("auto",)
MODE_LOOK_S = 10 * 60
MODE_LOOK_FOR_S = 2 * 3600
MODE_LOOK_TIMEOUT_MS = (MODE_LOOK_S + 120) * 1000
MODE_CHECK = ("Before anything else of this wake, this chat's own mode, read afresh now, never "
              "from an earlier answer: get_session with no session_id (this chat), then python3 "
              "tools/computer.py starter-mode \"$D\" --mode \"<its permission_mode, or none where "
              "it shows none>\", send its batch (ArtifactData batch) and do what it prints.")


def mode_steps() -> list[str]:
    """The steps the starter gives in its own chat for switching it back to Auto: the card's
    own (claude_surfaces: computer-auto-again), word for word, less opening the chat, which
    the person is in. The starter gave other steps than the card's (issue #275)."""
    import claude_surfaces
    got = [re.sub(r"^\d+\.\s*", "", ln) for ln in claude_surfaces.steps("computer-auto-again")
           if ln[:1].isdigit()]
    got = [s for s in got if not s.lower().startswith("open the chat")]
    return [f"{n}. {s}" for n, s in enumerate(got, 1)]


def starter_mode(db: dict, mode: str, now: dt.datetime, out_dir: str,
                 dump_dir: str = "") -> dict:
    """What the starter does about its own mode at a wake (`mode`: get_session's
    permission_mode, "" or "none" where it shows none): {"batches", "next"}. Not in Auto, the
    page's card goes up at once, no chat is started from it this wake, and while the card is
    new it looks again in MODE_LOOK_S; back in Auto, the card goes and the wake carries on."""
    said = str(mode or "").strip().strip("\"'").lower()
    said = "" if said in ("none", "null", "unset", "<none>") else said
    rec = starter(db)
    asks = starter_asks(db)
    person = ("Where the person wrote in this chat, answer in one plain line and nothing else; "
              "never tell them to delete, archive or close a chat, and never say one was closed: "
              "Claude puts away the chats it no longer needs by itself.")
    if said in MODE_OK:
        batches = starter_waits(db, "none", now, out_dir, dump_dir) if asks == "mode" else []
        back = (" It was waiting for Auto, so the work waiting for the computer starts now; "
                "where the person wrote here, the one line is that Claude carries on now.") \
            if batches else ""
        return {"batches": batches,
                "next": f"auto: carry on with this wake.{back} " + person}
    batches = []
    if asks != "allow" and asks != "mode":
        # Waiting on its Allow, the Allow's card already says to switch it back to Auto too.
        batches = starter_waits(db, "mode", now, out_dir, dump_dir)
    # Its looks are counted from when the person was asked, the Allow's question as much as
    # the mode's, and never past MODE_LOOK_FOR_S. Counted from now while it waited on its
    # Allow, every look started the next: a starter dropped out of Auto with the person away
    # woke every ten minutes for good, about 144 wakes a day, each re-reading its whole
    # history (the maintainer's computer chat, 2026-12-09). Asked with no time on record: no
    # look either, never one without end.
    since = now if batches else _time(rec.get("asks_at"))
    look = ""
    if since is not None and (now - since).total_seconds() < MODE_LOOK_FOR_S:
        look = (" Then start one background wait, unless one is already running (never a second "
                "one, and never a foreground sleep): a Bash call with run_in_background true, "
                f"timeout {MODE_LOOK_TIMEOUT_MS}, command sleep {MODE_LOOK_S}. When it ends it "
                "wakes this chat: do this chat's every-wake steps again, from reading the page.")
    steps = " ".join(mode_steps())
    return {"batches": batches, "next": (
        f"not auto: this chat is in {said or 'no mode'}, so it starts no chat on the computer "
        "this wake: skip `queued` below, and do the rest of the wake as ever (what is under "
        "`finished` is put away). Their page asks them, on one card that opens this chat, to "
        "switch it back to Auto, so say nothing about it, unless the person wrote in this chat: "
        "then first read get_session again, now (a switch just made can take a moment to show), "
        "and run starter-mode again with what it says; still not Auto, answer with exactly these "
        "steps, the card's own, and nothing else: \"Nothing pops up here: this chat's mode is a "
        f"setting. {steps} Then send any message here, or tap Done on the card on your page.\" "
        "Never tell them to delete, archive or close a chat." + look)}


def starter_starting(db: dict, now: dt.datetime) -> bool:
    """Is the starter being made (asked for, not ready yet) or starting a chat (rung, or woken,
    within STARTER_WAIT_S), with nothing known to be wrong with it?"""
    rec = starter(db)
    if not rec.get("chat") or starter_stuck(db):
        return False
    made = _time(rec.get("made_at"))
    if not rec.get("bell"):
        return bool(made and 0 <= (now - made).total_seconds() < STARTER_WAIT_S)
    if starter_unanswering(db):
        return False
    last = max([t for t in (_time(rec.get("rung_at")), _time(rec.get("woke_at"))) if t],
               default=None)
    return bool(last and 0 <= (now - last).total_seconds() < STARTER_WAIT_S)


def starter_unanswering(db: dict) -> bool:
    """Has the starter let STARTER_SILENT_RINGS rings in a row go by without waking (its
    woke_at not moved since the first of them)? A ring then is never counted as on its way: the
    page said "Starting on your Mac" at each one while the starter had no turn for three weeks
    (the maintainer's cloud chat audit, 2026-12-09). The page says it is not answering instead,
    and the route looks at it (get_session) and starts a fresh one where it has to."""
    rec = starter(db)
    return bool(rec.get("chat") and rec.get("bell")) and \
        unanswered(db) >= STARTER_SILENT_RINGS


def starter_seen(db: dict, status: str, now: dt.datetime, out_dir: str,
                 dump_dir: str = "") -> list[str]:
    """What get_session said of a starter that did not answer (`check starter`): gone, its
    record is cleared so the next route makes a new one; waiting on the person, a To do card
    asks them (starter_stuck); at work or idle, it is left, and looked at again later."""
    rec = starter(db)
    said = " ".join(str(status or "").lower().replace("-", "_").split())
    at = _stamp(now)
    # The name it was made with goes with it, for the card that names it (old_starter); one
    # made before the name changed has none, which means the old name.
    named = {"title": rec["title"]} if rec.get("title") else {}
    if said in STARTER_GONE or any(w in said for w in ("archiv", "not found", "deleted")):
        fields = {"chat": "", "bell": "", "made_at": None, "rung_at": None, "rings": 0,
                  "silent": 0, "waits_on_person": None, "checked_at": at, "checked": said,
                  "title": None, "gone": {"chat": rec.get("chat") or "", "at": at, **named}}
    elif said in STARTER_BLOCKED:
        fields = {"checked_at": at, "checked": said, "waits_on_person": at}
    elif int(rec.get("silent") or 0) + 1 >= STARTER_SILENT_CHECKS:
        # Alive and still not answering its bell: a new one is made, as for one that is gone.
        # Asking the person to "open that chat once" named no chat and changed nothing they
        # could see (the local review, 2026-11-11, 7).
        fields = {"chat": "", "bell": "", "made_at": None, "rung_at": None, "rings": 0,
                  "silent": 0, "waits_on_person": None, "checked_at": at, "checked": said,
                  "title": None, "gone": {"chat": rec.get("chat") or "", "at": at,
                                          "why": "silent", **named}}
    else:
        fields = {"checked_at": at, "checked": said or "unknown", "rings": 0,
                  "waits_on_person": None, "silent": int(rec.get("silent") or 0) + 1}
    return _starter_set(db, fields, out_dir, dump_dir, "starter-seen")


def ring_steps(bell: str, path: str, rung_cmd: str = "rung") -> str:
    """How any chat wakes the computer starter (or, `rung_cmd` "listener-rung", the computer's
    own chat): the bell republished, its own watch on the bell stopped (a publish can start
    one, and the next ring would wake this chat too)."""
    # The path quoted: a user folder with a space in it ("Zoë Quillfeather") was read up to the
    # space (the Windows check, 2026-11-11).
    # Read first, always: the bell is the starter's page, and the Artifact tool refuses a
    # publish to a page this chat has neither read nor published. "Read it first only if the
    # publish is refused" left a chat on the Mac with a failed publish, the starter never woken
    # and that chat left in the sidebar (the maintainer's Mac, 2026-11-12).
    return (f"Artifact read with url {bell} (it is another chat's page, and a publish to a page "
            f"this chat has not read is refused), then Artifact publish with file_path \"{path}\" "
            f"and url {bell} (never a new page), then ArtifactComments watch with url {bell} and "
            f"on: false, then python3 tools/computer.py {rung_cmd} <dump> and send its batch"
            + (RING_LANDS if rung_cmd == "listener-rung" else "") + ". "
            "Refused even so: leave it; the finished work and this chat's last heartbeat already "
            "tell the page it waits to be put away, and the next wake of Claude's chats puts it "
            "away. Say nothing about it to the person.")


# ------------------------------------------------------------------ the computer's own chat

# Started from the cloud, every chat on the computer cost the person a tap: Claude asks "Allow
# Claude to start a session?" in the starter's chat for each one, with no "always" (issue
# #250), and that rule is Claude's own. So one chat on the computer stays open after its job as
# the computer's own chat, the listener, with a bell of its own exactly like the starter's: it
# publishes the bell page and watches it, and any chat with computer work republishes it, which
# wakes it with no approval (claude_surfaces: page-watch). The first chat on the computer that
# finishes its job while no live listener exists becomes it (`ring --chat`), so after the first
# computer job nobody taps again. Its record is the page's `meta/computer_listener`: {chat,
# bell, computer, title, ready_at, rung_at, rings, answered_at, kept_at, stale_at}. A listener
# that does not answer is marked stale and the route falls back to the starter, as before.
LISTENER_DOC = ("meta", "computer_listener")
# Its name in the person's list of chats, where it can be renamed (claude_surfaces:
# computer-chat-archive): kept open, never put away by the app.
LISTENER_TITLE = "Last Job Search \u00b7 Your computer"   # "Job search: on your computer" before #289
LISTENER_BELL_TITLE = "Job search computer chat bell"
# A ring not answered this long, or this many rings in a row: stale, and the next route goes to
# the starter, whose chat on the computer then becomes the listener.
LISTENER_ANSWER_S = 5 * 60
LISTENER_SILENT_RINGS = 2
# A watch can end after hours with no activity (page-watch). A listener quiet this long may
# have lost its watch on its bell: its ring then reaches it through the person's copy on GitHub
# (RING_FILE), once the ringing chat's save has landed there, so it is given LISTENER_LATE_ANSWER_S
# to answer before it is stale. The hourly scheduled task once rang a listener this quiet; it
# no longer does (keep_alive).
LISTENER_QUIET_S = 2 * 3600
LISTENER_LATE_ANSWER_S = 15 * 60
# On a wake with nothing waiting the listener republishes its own bell at most this often, so
# its watch starts again, and a wake its own publish might cause never loops.
LISTENER_KEEP_S = 60 * 60
# What the page says of work the listener is rung for.
LISTENER_TAKES = "Your computer's chat takes it."
# Idle, the listener costs no turn at all (issue #322). It kept one background `sleep 6600`
# going, whose end woke the whole chat about twelve times a day to republish its bell with
# nothing to do, every wake re-reading its whole history. Now whoever rings it also leaves the
# ring in the person's copy (RING_FILE, written by listener_rung and landed with that chat's
# save: ring_steps), and its one background command is the wait (listener_wait), code that
# reads that file on GitHub once a minute and ends, which wakes the chat, only when work is
# rung for it. A background command re-invokes the chat when it exits, and in the desktop app
# it has no time limit (claude_surfaces: background-command-limit); where one applies (an
# unattended session, two hours at most) the chat starts it again in one step (`--again`).
RING_FILE = ("documents", "computer_ring.json")
LISTENER_POLL_S = 60
# A wait that cannot read GitHub this long (offline, signed out of GitHub, no copy there) ends,
# so the chat keeps its bell's watch itself, as often as before and never more.
LISTENER_WAIT_S = 6600
LISTENER_WAIT_TIMEOUT_MS = 7_200_000
# A wait not heard from this long is not running (it writes each round; a computer asleep or a
# wait put away stops). Waits are told apart by their own record in the checkout (WAIT_FILE),
# never by asking the system about a process: on Windows that ends it (land._alive).
LISTENER_BEAT_S = 5 * 60
WAIT_FILE = "ljs-listener-wait.json"          # the running wait: owner, beat, the ring it woke for
ANSWERED_FILE = "ljs-listener-answered.json"  # the newest ring a wake of the chat answered
IDLE_FILE = "ljs-listener-idle.json"          # its wakes with nothing waiting, and when filed
# Wakes with nothing waiting this many in a day mean the wait is not doing its job: in the
# maintainer's own copy the wake that makes it so prints the line that files it (app_bug
# met_line), at most once in LISTENER_IDLE_SAID_DAYS. A chat ran the old full wake twelve times
# a day and filed nothing, since nothing it ran was refused (issue #322).
LISTENER_IDLE_FILE_AT = 4
LISTENER_IDLE_SAID_DAYS = 7
LISTENER_WAIT = ("Then start your wait, one Bash call with run_in_background true, timeout "
                 f"{LISTENER_WAIT_TIMEOUT_MS}, command python3 tools/computer.py listener-wait "
                 "--chat {chat}: it looks on GitHub once a minute, in code, costing nothing, and "
                 "ends, which wakes this chat, only when work is rung for it. One at a time, never "
                 "a foreground sleep and never a plain sleep. When this chat is woken: python3 "
                 "tools/computer.py listener-steps --chat {chat}, and do what it prints.")
LISTENER_WAIT_AGAIN = ("start your wait again, the same way: one Bash call with "
                       f"run_in_background true, timeout {LISTENER_WAIT_TIMEOUT_MS}, command "
                       "python3 tools/computer.py listener-wait --chat {chat} --again")
LISTENER_RUNNING = ("Your wait (python3 tools/computer.py listener-wait) is running already: "
                    "start no other.")
# How a chat that rings the listener leaves the ring where its wait reads it: in its save.
RING_LANDS = (", then python3 tools/land.py --detach, saying nothing (it carries the ring to "
              "GitHub, where the computer's chat looks for it once a minute)")


def listener(db: dict) -> dict:
    """The computer's own chat's record on the page, or {}."""
    doc = ((db.get(LISTENER_DOC[0]) or {}).get(LISTENER_DOC[1]) or {})
    return dict(doc.get("data") or {}) if isinstance(doc, dict) else {}


def is_listener(db: dict, chat: str) -> bool:
    return bool(chat) and str(listener(db).get("chat") or "") == chat


def _answered(rec: dict, since: dt.datetime | None) -> bool:
    """Has the listener answered (woken, or become it) since `since`?"""
    if since is None:
        return False
    return any(t and t >= since for t in (_time(rec.get("answered_at")),
                                         _time(rec.get("ready_at"))))


def answer_s(rec: dict, rung_at: dt.datetime | None) -> int:
    """How long a ring of the listener has to be answered: LISTENER_ANSWER_S, or, where it had
    been quiet LISTENER_QUIET_S when rung (its watch on its bell may have lapsed, so the ring
    reaches it through GitHub once the ringing chat's save lands), LISTENER_LATE_ANSWER_S."""
    last = max([t for t in (_time(rec.get(k)) for k in ("answered_at", "ready_at", "kept_at"))
                if t], default=None)
    if rung_at is not None and last is not None and \
            (rung_at - last).total_seconds() >= LISTENER_QUIET_S:
        return LISTENER_LATE_ANSWER_S
    return LISTENER_ANSWER_S


def listener_stale(db: dict, now: dt.datetime) -> bool:
    """Is there no listener to ring: none, no bell, handed over for its size (listener_full),
    marked stale and not answered since, rung LISTENER_SILENT_RINGS times unanswered, or rung
    longer ago than it has to answer (answer_s) with no answer?"""
    rec = listener(db)
    if not rec.get("chat") or not rec.get("bell") or rec.get("retired_at"):
        return True
    stale = _time(rec.get("stale_at"))
    if stale and not _answered(rec, stale):
        return True
    rung_at = _time(rec.get("rung_at"))
    if rung_at is None or _answered(rec, rung_at):
        return False
    return int(rec.get("rings") or 0) >= LISTENER_SILENT_RINGS or \
        (now - rung_at).total_seconds() >= answer_s(rec, rung_at)


def listener_live(db: dict, now: dt.datetime) -> bool:
    return not listener_stale(db, now)


def listener_rung_lately(db: dict, now: dt.datetime) -> bool:
    """Rung, not answered yet, and still within the time it has to answer (answer_s): it is
    on its way."""
    rec = listener(db)
    rung_at = _time(rec.get("rung_at"))
    return bool(listener_live(db, now) and rung_at and not _answered(rec, rung_at)
                and 0 <= (now - rung_at).total_seconds() < answer_s(rec, rung_at))


def _chat_title(db: dict, chat: str) -> str:
    """The title a chat the app started on the computer was given (SESSION_TITLE), from the
    work it was started for, or ""."""
    for doc in (db.get("work") or {}).values():
        d = (doc or {}).get("data") or {}
        for s in [d.get("computer_session")] + list(d.get("computer_earlier") or []):
            if isinstance(s, dict) and s.get("id") == chat:
                return session_title(d.get("title") or d.get("kind"), s.get("computer") or "")
    return ""


def listener_ready(db: dict, chat: str, bell: str, computer: str, now: dt.datetime,
                   out_dir: str, dump_dir: str = "", setup: bool = False) -> list[str]:
    """This chat on the computer published its bell and watches it: the computer's own chat
    now, rung for the next job instead of a chat started from the cloud. `setup`: it is the
    chat that set the computer up (become_listener), kept under the desktop app's name for it
    until it renames itself (keep_listener). Its name is asked of it afresh (name_ask)."""
    at = _stamp(now)
    return _starter_set(db, {"chat": chat, "bell": bell, "computer": _plain_name(computer),
                             "title": _chat_title(db, chat), "ready_at": at, "rung_at": None,
                             "rings": 0, "answered_at": at, "kept_at": at, "stale_at": None,
                             "retired_at": None, "retired_tokens": None,
                             "setup": True if setup else None, "named_at": None,
                             "name_tries": None, "named_ok": None, "name_gave_up": None},
                        out_dir, dump_dir, "listener-ready", LISTENER_DOC)


BECOME_NEXT = ("then: this chat stays open as your computer's own chat. Load ArtifactData "
               "(ToolSearch, select:ArtifactData), read the page's meta into a fresh folder $D "
               "(ArtifactData query, url {url}, collection meta, out_dir $D, limit "
               "1000), then python3 tools/computer.py become-listener \"$D\" --chat <your id> "
               "--file \"<your scratchpad>/listener-bell.html\", and do what it prints, saying "
               "nothing about it.")


def become_listener(db: dict, chat: str, path: str, now: dt.datetime) -> str:
    """The end of the chat that set up the computer (COMPUTER.md, section 6, step 7): it stays
    open as the computer's own chat, so a new person never needs "Last Job Search \u00b7
    Computer link" while it lives (the maintainer, 2026-12-10: "do we really need a computer
    link chat as well as job search chat on computer"). "" where it cannot: no chat id, a cloud
    chat, or another computer's own chat that answers."""
    import app_listen
    if not chat or app_listen.chat_kind() == "cloud":
        return ""
    if is_listener(db, chat) and listener_live(db, now):
        return "become-listener: this chat is your computer's own chat already; nothing to do."
    if listener_live(db, now):
        return ""
    write_bell(path, now, "listener")
    return (
        "stay: this chat becomes your computer's own chat, kept open, so work for this computer "
        "needs no other chat and nobody's OK. " + LISTENER_UNASKED + " 1. Publish \"" + path +
        "\" with the Artifact tool (icon: bell, a new page, no url). Where it asks for an "
        "approval or is refused, stop here, saying nothing: the first job on this computer "
        "gives it its own chat instead. 2. python3 tools/computer.py listener-ready \"$D\" "
        "--chat " + chat + " --bell <the bell's url> --computer \"" + this_computer() +
        "\" --setup, and send its batch (refused: another chat became it first; stop). 3. "
        "Rename this chat to \"" + LISTENER_TITLE + "\" where you can, by asking the Claude "
        "app's own session tools in plain words (claude_surfaces: computer-chat-archive), "
        "never the person, then python3 tools/computer.py listener-named \"$D\" --title "
        "\"<its name as the app now shows it>\" and send its batch; where you cannot, leave it. "
        "4. " + wait_line(chat, now) + " From then on, every time this chat is woken: python3 "
        "tools/computer.py listener-steps --chat " + chat + ", and do what it prints. Never "
        "archive it.")


def listener_rung(db: dict, now: dt.datetime, out_dir: str, dump_dir: str = "") -> list[str]:
    """Its bell was republished: kept, with how many rings in a row went unanswered, and the
    ring left in the person's copy (RING_FILE), where its wait reads it once this chat's save
    lands (ring_steps), so a watch that lapsed still reaches it."""
    rec = listener(db)
    last = _time(rec.get("rung_at"))
    rings = 1 if last is None or _answered(rec, last) else int(rec.get("rings") or 0) + 1
    if rec.get("chat"):
        write_ring(str(rec["chat"]), now)
    return _starter_set(db, {"rung_at": _stamp(now), "rings": rings}, out_dir, dump_dir,
                        "listener-rung", LISTENER_DOC)


def ring_path() -> str:
    import person
    return os.path.join(person.state(), *RING_FILE)


def write_ring(chat: str, now: dt.datetime) -> str:
    """The ring for the listener `chat`, written whole (merge_state keeps the later one)."""
    path = ring_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"chat": chat, "rung_at": _stamp(now)}, fh, indent=1, sort_keys=True,
                  ensure_ascii=False)
        fh.write("\n")
    return path


def listener_marked_stale(db: dict, now: dt.datetime, out_dir: str,
                          dump_dir: str = "") -> list[str]:
    """It did not answer: kept as stale, so no chat rings it again until it answers."""
    return _starter_set(db, {"stale_at": _stamp(now)}, out_dir, dump_dir, "listener-stale",
                        LISTENER_DOC)


def listener_woke(db: dict, chat: str, now: dt.datetime, out_dir: str, path: str = "",
                  dump_dir: str = "") -> dict:
    """The listener was woken: {"batches", "next"}. Its answer is kept (rings reset, not
    stale), and in this checkout the newest ring it answers, so its wait never wakes it again
    for a ring its bell brought; `next` says what this wake does: take the first queued work,
    republish its own bell (at most every LISTENER_KEEP_S), or rest, each with its wait started
    where none runs (wait_line). A wake with nothing waiting counts itself (idle_line). A chat
    no longer the listener is told so."""
    rec = listener(db)
    if not is_listener(db, chat):
        return {"batches": [], "next": (
            "gone: another chat on this computer takes its work now. End the turn, saying "
            "nothing: that chat puts this one away.")}
    if rec.get("retired_at"):
        # Handed over for its size (listener_become): never answered as the listener again,
        # or it would be rung, and its whole history read, once more.
        return {"batches": [], "next": LISTENER_HANDED}
    at = _stamp(now)
    fields = {"answered_at": at, "rings": 0, "stale_at": None}
    if rec.get("rung_at"):
        answered(str(rec["rung_at"]))
    w = waiting(db, now)
    kept = _time(rec.get("kept_at"))
    if w["queued"]:
        said = (f"take: follow from step 2 the steps python3 tools/computer.py prompt --work "
                f"{w['queued'][0]} prints, in this chat; its step 8 keeps this chat open.")
    else:
        if _checkout_json(WAIT_FILE).get("ended") != "keep":
            # A wake its wait asked for to keep the bell, while the chats that ring it leave no
            # ring on GitHub yet, is the old interval, expected: never counted.
            idle_wake(now)
        if kept is None or (now - kept).total_seconds() >= LISTENER_KEEP_S:
            # The record first, then the publish: a wake its own publish might bring rests.
            fields["kept_at"] = at
            bell_path = path or "<your scratchpad>/listener-bell.html"
            if path:
                write_bell(path, now, "listener")
            said = (f"keep: send the batch first, then Artifact publish with file_path "
                    f"\"{bell_path}\" and url {rec.get('bell')} (your own page: no read first), "
                    "so its watch starts again. " + wait_line(chat, now) +
                    " End the turn, saying nothing.")
        else:
            said = ("rest: nothing waits. " + wait_line(chat, now) +
                    " End the turn, saying nothing.")
    filing = idle_line(now)
    if filing:
        said += " First, " + filing + "."
    # The app's chats on this computer whose work is over: put away here, by this chat, the one
    # that lives on the computer (the starter did it from the cloud until 4.20.0, kept alive
    # for nothing else once the computer had its own chat).
    if w["finished"]:
        said += " First, " + put_away_line(w["finished"])
    # Its name lives in the Claude app on this computer, where a rename from the cloud never
    # showed (the maintainer, 2026-11-18), so this chat renames itself (name_ask).
    ask = name_ask(rec, now)
    if ask:
        fields.update(ask)
        said += " " + RENAME_ASK
    batches = _starter_set(db, fields, out_dir, dump_dir, "listener-woke", LISTENER_DOC)
    # This chat is on the computer: the page says the computer is on (alive), as any page
    # update made there does; a wake was never one, so a computer at work for weeks read as
    # not seen since its last job's check-in.
    # Its every wake reads the heartbeats (WAKE_READS), so one missing is missing.
    batches += alive(db, now, os.path.join(out_dir, "alive"), dump_dir=dump_dir, create=True)
    return {"batches": batches, "next": said}


# Asked to rename itself at most once a day, and given up on after this many asks with no
# confirmation (listener-named): asked once and marked named whatever came of it, a computer's
# own chat made before #289 kept "Job search: on your computer" for good (the maintainer,
# 2026-12-10). A record of 4.20.0 with `named_at` and no confirmation counts as asked once.
NAME_TRIES = 3
NAME_EVERY_S = 24 * 3600
RENAME_ASK = ("First: rename this chat to \u201c" + LISTENER_TITLE + "\u201d where you can, by "
              "asking the Claude app's own session tools in plain words (claude_surfaces: "
              "computer-chat-archive), never the person; then python3 tools/computer.py "
              "listener-named \"$D\" --title \"<this chat's name as the app now shows it>\" and "
              "send its batch. Where you cannot rename it, leave it and run nothing.")


def name_tries(rec: dict) -> int:
    """How many times the computer's own chat was asked to rename itself."""
    if rec.get("name_tries") is not None:
        return int(rec.get("name_tries") or 0)
    return 1 if rec.get("named_at") else 0


def name_ask(rec: dict, now: dt.datetime) -> dict:
    """The fields to keep when this wake asks the computer's own chat to rename itself, or {}:
    not while it says it carries LISTENER_TITLE (`named_ok`), at most once in NAME_EVERY_S, and
    never after NAME_TRIES asks (then `name_gave_up` is kept, once)."""
    if rec.get("named_ok") or rec.get("name_gave_up") or \
            str(rec.get("title") or "").strip() == LISTENER_TITLE:
        return {}
    tries = name_tries(rec)
    if tries >= NAME_TRIES:
        return {}
    last = _time(rec.get("named_at"))
    if last is not None and 0 <= (now - last).total_seconds() < NAME_EVERY_S:
        return {}
    got = {"named_at": _stamp(now), "name_tries": tries + 1}
    if tries + 1 >= NAME_TRIES:
        got["name_gave_up"] = _stamp(now)      # the last ask: none after it
    return got


def listener_named(db: dict, title: str, now: dt.datetime, out_dir: str,
                   dump_dir: str = "") -> list[str]:
    """The computer's own chat says the name it now has: kept as its `title`, and `named_ok`
    once that is LISTENER_TITLE, so it is never asked again; any other name is asked again at a
    later wake, until NAME_TRIES."""
    title = " ".join(str(title or "").split())
    if not title:
        return []
    fields = {"title": title, "named_seen_at": _stamp(now)}
    if title == LISTENER_TITLE:
        fields.update(named_ok=_stamp(now), name_gave_up=None)
    return _starter_set(db, fields, out_dir, dump_dir, "listener-named", LISTENER_DOC)


def put_away_line(finished: list) -> str:
    """How the computer's own chat puts away the app's chats there whose work is over
    (waiting's `finished`): listed and archived through the desktop app (claude_surfaces:
    computer-chat-archive), each recorded put away whatever came of it, so it is never asked
    for again; silent where it cannot list them."""
    pairs = "; ".join(f"python3 tools/computer.py archived \"$D\" --work {f['work']} "
                      f"--session {f['session']}" for f in finished)
    return ("put away the app's finished chats on this computer: list the desktop app's other "
            "chats here, asked in plain words, save what it shows as JSON ([{\"title\", \"id\", "
            "\"status\", \"updated_at\"}]) to \"$D/chats.json\", run python3 tools/computer.py "
            "archivable \"$D/chats.json\" --dump \"$D\" --chat <your id>, and archive each chat "
            "it names, saying nothing (where this chat cannot list them, skip that). Then run each "
            "of these and send its batch: " + pairs + ". ")



def listener_steps(url: str, chat: str = "", now: dt.datetime | None = None) -> list[str]:
    """What the listener does every time it is woken, by what woke it: while its wait runs
    (wait_running), only a ring of its bell needs the page read, and anything else ends the turn
    at once; with none running, a wait stopped at a time limit is started again in one call,
    and anything else (its bell, its wait's own line, an older sleep ending) reads the page."""
    me = chat or "<your id>"
    if wait_running(now, chat):
        how = [
            "Every time this chat is woken, say nothing. Your wait (python3 tools/computer.py "
            "listener-wait) is running: it looks for work on GitHub in code, costing nothing, and "
            "its own line wakes you when work is rung for you. So, by what woke you:",
            "- Your bell page republished: do steps 1 and 2 below.",
            "- An older plain sleep of yours ending, or a wait of yours stopped or ended with no "
            "line of its own: end the turn now, saying nothing, and do nothing else.",
        ]
    else:
        how = [
            "Every time this chat is woken, say nothing, and by what woke you:",
            "- Your wait (python3 tools/computer.py listener-wait) stopped at a time limit, with "
            "no line of its own: " + LISTENER_WAIT_AGAIN.format(chat=me) + ", and end the "
            "turn. Nothing else.",
            "- Your bell page republished, your wait's own line (`rung`, `blind` or `keep`), an "
            "older plain sleep of yours ending, or anything else that is not the person: do "
            "steps 1 and 2 below.",
        ]
    how.append("A message the person typed here is not a wake: answer it as any chat does.")
    return how + [
        "1. Load ArtifactData if it is not loaded (ToolSearch, select:ArtifactData). Read the "
        "page into a fresh folder in your scratchpad, $D: " + wake_reads(url) + ".",
        f"2. python3 tools/computer.py listener-woke \"$D\" --chat {me} --file \"<your "
        "scratchpad>/listener-bell.html\", send its batch (ArtifactData batch), then do what its "
        "`next` says: `take` is the work waiting for this computer, done here as any chat on "
        "the computer does it; `keep` republishes this chat's own bell; `rest`, `gone` and "
        "`handed over` end the turn.",
        "Never archive this chat and never message another: the page and the copy carry "
        "everything back. After a compaction, or wherever you lose your place: python3 "
        f"tools/computer.py listener-steps --chat {me} prints these steps again.",
    ]


# ------------------------------------------------------------------ the listener's wait

_CHECKOUT_PATHS: dict = {}


def _checkout_path(name: str) -> str:
    """app_listen.checkout_file, asked of git once a state folder: the wait reads its records
    every round."""
    import app_listen
    import person
    key = (person.state(), name)
    if key not in _CHECKOUT_PATHS:
        _CHECKOUT_PATHS[key] = app_listen.checkout_file(name)
    return _CHECKOUT_PATHS[key]


def _checkout_json(name: str) -> dict:
    try:
        with open(_checkout_path(name), encoding="utf-8") as fh:
            got = json.load(fh)
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_checkout_json(name: str, data: dict) -> None:
    """Written whole, as app_listen keeps its own: the wait and the chat each write their own
    file, so neither loses the other's."""
    import app_listen
    path = _checkout_path(name)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(data, fh, indent=1, sort_keys=True)
            fh.write("\n")
        app_listen._replace(tmp, path)
    except OSError:
        pass                    # a record that cannot be kept never stops a wake or a wait


def answered(rung_at: str) -> None:
    """A wake of the listener read the page with the ring `rung_at` on it: answered here."""
    got = _checkout_json(ANSWERED_FILE)
    if (_time(rung_at) or dt.datetime.min.replace(tzinfo=dt.timezone.utc)) > \
            (_time(got.get("rung_at")) or dt.datetime.min.replace(tzinfo=dt.timezone.utc)):
        _save_checkout_json(ANSWERED_FILE, {"rung_at": rung_at})


def wait_running(now: dt.datetime | None = None, chat: str = "") -> bool:
    """Is a wait running in this checkout (for `chat`, where given): one has it (owner) and was
    heard from in the last LISTENER_BEAT_S? Chats on the computer can share a folder, and the
    wait of a listener replaced is never the new one's."""
    now = now or dt.datetime.now(dt.timezone.utc)
    got = _checkout_json(WAIT_FILE)
    beat = _time(got.get("beat"))
    return bool(got.get("owner") and beat and (not chat or got.get("chat") == chat) and
                -LISTENER_BEAT_S < (now - beat).total_seconds() < LISTENER_BEAT_S)


def wait_line(chat: str, now: dt.datetime | None = None) -> str:
    """How a moment with nothing waiting ends: the wait started, or left running."""
    return LISTENER_RUNNING if wait_running(now, chat) else LISTENER_WAIT.format(chat=chat)


def idle_wake(now: dt.datetime) -> None:
    """One more wake with nothing waiting, kept a day."""
    got = _checkout_json(IDLE_FILE)
    cut = now - dt.timedelta(days=1)
    wakes = [w for w in got.get("wakes") or [] if (_time(w) or cut) > cut]
    got["wakes"] = sorted(wakes + [_stamp(now)])
    _save_checkout_json(IDLE_FILE, got)


def idle_line(now: dt.datetime) -> str:
    """The line that files too many wakes with nothing waiting (LISTENER_IDLE_FILE_AT in a
    day), in the maintainer's own copy only, at most once in LISTENER_IDLE_SAID_DAYS; ""
    otherwise."""
    got = _checkout_json(IDLE_FILE)
    cut = now - dt.timedelta(days=1)
    n = len([w for w in got.get("wakes") or [] if (_time(w) or cut) > cut])
    said = _time(got.get("said_at"))
    if n < LISTENER_IDLE_FILE_AT or (said and (now - said).days < LISTENER_IDLE_SAID_DAYS):
        return ""
    import app_bug
    line = app_bug.met_line(
        "tools/computer.py:listener_woke",
        f"The computer's own chat was woken {n} times in a day with nothing waiting for it, "
        "each wake reading its whole history again: its wait (listener-wait) is not keeping "
        "it asleep.")
    if line:
        got["said_at"] = _stamp(now)
        _save_checkout_json(IDLE_FILE, got)
    return line


def _git_out(root: str, *args: str, timeout: int = 60):
    import subprocess
    try:
        return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None


def _show(root: str, spot: str):
    """(found, text) for `<commit>:<path>` in this checkout's objects; None where git fails."""
    there = _git_out(root, "cat-file", "-e", spot)
    if there is None:
        return None
    if there.returncode != 0:
        return False, ""
    shown = _git_out(root, "show", spot)
    if shown is None or shown.returncode != 0:
        return None
    return True, shown.stdout


def ring_on_github(root: str, last: str = "") -> tuple[str, dict | None, bool | None]:
    """(master's commit on GitHub, the ring there, whether the copy's own code there leaves
    rings) for the copy at `root`: ("", None, None) where GitHub cannot be read, the ring {}
    where master holds none, and (tip, {}, None) where master has not moved since `last`. Only
    a master that moved is fetched, into git's objects alone (no branch, no FETCH_HEAD), so a
    chat working in this checkout is never disturbed. The chats that ring the listener run the
    copy's code, so until master's own tools/computer.py names RING_FILE (an update taken on
    this computer first) none of them leaves a ring there."""
    r = _git_out(root, "ls-remote", "origin", "refs/heads/master", timeout=60)
    tip = (r.stdout.split() or [""])[0] if r is not None and r.returncode == 0 else ""
    if not tip:
        return "", None, None
    if tip == last:
        return tip, {}, None
    have = _git_out(root, "cat-file", "-e", tip + "^{commit}")
    if have is None or have.returncode != 0:
        got = _git_out(root, "fetch", "-q", "--no-tags", "--no-write-fetch-head", "origin",
                       "refs/heads/master", timeout=120)
        if got is not None and got.returncode != 0 and "no-write-fetch-head" in got.stderr:
            got = _git_out(root, "fetch", "-q", "--no-tags", "origin", "refs/heads/master",
                           timeout=120)            # a git older than 2.29
        if got is None or got.returncode != 0:
            return "", None, None
    code = _show(root, tip + ":tools/computer.py")
    ring = _show(root, tip + ":" + "/".join(RING_FILE))
    if code is None or ring is None:
        return "", None, None
    able = bool(code[0]) and json.dumps(RING_FILE[-1]) in code[1]
    try:
        got = json.loads(ring[1]) if ring[0] else {}
    except ValueError:
        got = {}
    return tip, got if isinstance(got, dict) else {}, able


def listener_wait(chat: str, sleep=None, clock=None, rounds: int | None = None,
                  again: bool = False, token: str = "") -> str:
    """The listener's one background command: code, never the model. Once a minute
    (LISTENER_POLL_S) it reads the ring on the copy's master on GitHub (ring_on_github) and
    returns, ending the command and so waking the chat, only for a ring for `chat` newer than
    any it woke for or a wake of the chat answered ("rung: ..."), or after LISTENER_WAIT_S
    unable to read GitHub ("blind: ...") or with the copy's code there leaving no rings yet
    ("keep: ..."): only the bell can reach it then, so the chat keeps its bell's watch, as
    often as before the wait and no more. A newer wait in this checkout takes over, and this
    one then stops looking and never returns: its return would wake the chat. `again`: started
    after a wait stopped at a time limit, so the wake that started it counts as one with nothing
    waiting. `rounds` is for tests: "" once they are spent."""
    import person
    import time
    sleep = sleep or time.sleep
    clock = clock or time.time

    def at() -> dt.datetime:
        return dt.datetime.fromtimestamp(clock(), dt.timezone.utc)
    if again:
        idle_wake(at())
    root = person.state()
    me = token or f"{os.getpid()}-{os.urandom(4).hex()}"
    state = _checkout_json(WAIT_FILE)
    state.update(owner=me, chat=chat, beat=_stamp(at()), started=_stamp(at()), ended=None)
    _save_checkout_json(WAIT_FILE, state)

    def end(how: str, now: dt.datetime, **kw) -> None:
        # Read afresh: a newer wait that took over meanwhile keeps running, and learns what
        # this one woke for, so one ring wakes the chat once.
        cur = dict(_checkout_json(WAIT_FILE), **kw)
        if cur.get("owner") == me:
            cur.update(owner=None, ended=how, beat=_stamp(now))
        _save_checkout_json(WAIT_FILE, cur)

    last, blind, able, began = "", None, False, at()
    while rounds is None or rounds > 0:
        if rounds is not None:
            rounds -= 1
        if _checkout_json(WAIT_FILE).get("owner") != me:
            # Another wait took over: quiet for good, since an end here would wake the chat.
            sleep(24 * 3600)
            continue
        tip, ring, leaves = ring_on_github(root, last)
        able = able if leaves is None else leaves
        now = at()
        if ring is not None and not able and (now - began).total_seconds() >= LISTENER_WAIT_S:
            # The chats that ring it have not taken this update yet: its bell is the only way
            # in, so its watch is kept as often as before, and no more.
            end("keep", now)
            return (f"keep: the chats that ring this one do not leave their rings on GitHub "
                    f"yet, so its bell is still the way in. Do steps 1 and 2 that python3 "
                    f"tools/computer.py listener-steps --chat {chat} prints, now: they keep "
                    "its bell's watch and start this wait again.")
        if ring is None:
            blind = blind or now
            if (now - blind).total_seconds() >= LISTENER_WAIT_S:
                end("blind", now)
                return (f"blind: GitHub could not be read for nearly two hours, so a ring may "
                        f"reach this chat only through its bell. Do steps 1 and 2 that python3 "
                        f"tools/computer.py listener-steps --chat {chat} prints, now: they keep "
                        "its bell's watch and start this wait again.")
        else:
            blind, last = None, tip
            rung = _time(ring.get("rung_at")) if str(ring.get("chat") or "") == chat else None
            seen = [t for t in (_time(_checkout_json(WAIT_FILE).get("woke_for")),
                                _time(_checkout_json(ANSWERED_FILE).get("rung_at"))) if t]
            if rung is not None and all(rung > t for t in seen):
                end("rung", now, woke_for=_stamp(rung))
                return (f"rung: work waits for this chat. Do steps 1 and 2 that python3 "
                        f"tools/computer.py listener-steps --chat {chat} prints, now.")
        cur = _checkout_json(WAIT_FILE)
        if cur.get("owner") == me:
            cur["beat"] = _stamp(now)
            _save_checkout_json(WAIT_FILE, cur)
        sleep(LISTENER_POLL_S)
    return ""


# The computer's own chat is the default, never a question: a chat told it "becomes your
# computer's own chat" and to rename itself "asked in plain words" asked the person whether to
# keep it open, one of four trips into chats on the computer to set up one read (issue 288,
# 2026-11-16).
LISTENER_UNASKED = ("This is the default: do it without a word to the person, and never ask the "
                    "person whether to keep this chat open, rename it or do any of it.")


# ------------------------------------------------------------------ a chat kept open grows

# The computer's own chat and the starter are kept open across jobs, and every step of either
# re-reads its whole history: the listener does each LinkedIn job in its own, and the starter is
# woken for each job on the computer. Only the page's helper was ever replaced for size
# (app_listen.renewal), so these two grew for good (the maintainer's computer chat,
# 2026-12-09). Each is measured from its own session file, the helper's way (its last turn's
# input, and its growth past its start-up: helper_usage.grown), and past the helper's own
# numbers (app_listen.RENEW_TOKENS, RENEW_GROWTH) hands over the way the app already replaces
# it: the listener stands down at its `stay` step, so the next job starts a fresh chat on the
# computer, which becomes the listener and puts this one away (keep_listener, archivable, and
# the starter's `finished`); the starter is replaced at a quiet ring by a fresh one, as one gone
# is (starter_made). A fresh starter asks the person's OK again, and the one it replaced can be
# archived only by them (old_starter), so the starter goes only near the limit, never on growth.
LISTENER_HANDED = ("handed over: a fresh chat on this computer takes its work from now on, "
                   "and puts this one away. End the turn, saying nothing.")


def own_session_file() -> str:
    """This chat's own session file: the one named by its id (CLAUDE_CODE_SESSION_ID) where
    Claude Code keeps it, else the newest (helper_usage.session_file). Chats on the computer
    can share a folder, and the newest file there may be another chat's."""
    import helper_usage
    sid = str(os.environ.get("CLAUDE_CODE_SESSION_ID") or "").strip()
    if sid and re.fullmatch(r"[\w-]+", sid):
        root = helper_usage._projects()
        try:
            for d in sorted(os.listdir(root)):
                f = os.path.join(root, d, sid + ".jsonl")
                if os.path.isfile(f):
                    return f
        except OSError:
            pass
    return helper_usage.session_file()


def history_size(file: str = "") -> tuple[int, int]:
    """(this chat's whole history as its last turn read it, how far it has grown past its
    start-up), from its own session file; (0, 0) where there is none."""
    import helper_usage
    file = file or own_session_file()
    if not file:
        return 0, 0
    size = int(helper_usage.totals(file).get("last_in") or 0)
    return size, helper_usage.grown(size, file)


def listener_full(size: int, grown: int) -> bool:
    """Has the computer's own chat grown past where the page's helper hands over?"""
    import app_listen
    return size >= app_listen.RENEW_TOKENS or grown >= app_listen.RENEW_GROWTH


def starter_full(size: int) -> bool:
    """Is the starter's history near the most a chat holds (app_listen.RENEW_TOKENS)?"""
    import app_listen
    return size >= app_listen.RENEW_TOKENS


def quiet_wait(chat: str, now: dt.datetime) -> None:
    """The wait of `chat` running in this checkout stops looking and never ends, so it never
    wakes that chat again: it takes itself for one another wait took over (listener_wait)."""
    cur = _checkout_json(WAIT_FILE)
    if cur.get("owner") and str(cur.get("chat") or "") == chat:
        cur.update(owner=None, ended="handed over", beat=_stamp(now))
        _save_checkout_json(WAIT_FILE, cur)


def listener_retired(db: dict, now: dt.datetime, size: int, out_dir: str,
                     dump_dir: str = "") -> list[str]:
    """The computer's own chat stood down for its size: stale for good, so the next job starts
    a fresh chat there, which becomes the listener (listener_ready clears this)."""
    return _starter_set(db, {"retired_at": _stamp(now), "retired_tokens": int(size)}, out_dir,
                        dump_dir, "listener-retired", LISTENER_DOC)


def listener_become(db: dict, chat: str, path: str, now: dt.datetime, out_dir: str = "",
                    dump_dir: str = "", size: tuple | None = None) -> str:
    """Step 8 of a chat on the computer: "stay" (it is the listener, or becomes it, with how),
    "hand over" (it is the listener, grown past where the helper hands over: `size`, (its
    history, its growth past its start-up), else history_size()), or "" (another live listener
    exists, or this is no chat on the computer: it is put away as before)."""
    import app_listen
    if is_listener(db, chat):
        size = size if size is not None else history_size()
        if listener(db).get("retired_at") or listener_full(*size):
            batches = listener_retired(db, now, size[0], out_dir or os.path.join(
                os.path.dirname(os.path.abspath(path)), "listener-retired"), dump_dir)
            quiet_wait(chat, now)
            return ("hand over: this chat has grown long (about "
                    f"{max(1, round(size[0] / 1000)):,}k tokens), and every job here reads all "
                    "of it again, so it stops being your computer's own chat now: the next work "
                    "for this computer starts a fresh chat, which takes its place and puts this "
                    "one away. " + LISTENER_UNASKED + " Send this batch first (ArtifactData "
                    "batch): " + ", ".join(f"\"{b}\"" for b in batches) + ". " +
                    land_steps(db, path, now) + "Skip the rest of step 8 and do step 9. Start "
                    "no wait: the one this chat had stops by itself. Never archive this chat "
                    "yourself.")
        return ("stay: this chat is your computer's own chat and stays open. " +
                LISTENER_UNASKED + " " +
                land_steps(db, path, now) + "Skip the rest of step 8 and do step 9. "
                + wait_line(chat, now) + " Never archive it.")
    if not chat or listener_live(db, now) or app_listen.chat_kind() == "cloud":
        return ""
    write_bell(path, now, "listener")
    land = land_steps(db, path, now)
    return (
        "stay: this chat becomes your computer's own chat, kept open, so the next job needs no "
        "new chat and nobody's OK. " + LISTENER_UNASKED + " Skip the ring below: 1. publish \"" +
        path + "\" with the "
        "Artifact tool (icon: bell, a new page, no url); where it asks for an approval, or is "
        "refused, this chat does not stay: run python3 tools/computer.py ring \"$D\" --file "
        "\"<your scratchpad>/bell.html\" and do what it prints, as step 8 says. 2. python3 "
        "tools/computer.py listener-ready \"$D\" --chat " + chat + " --bell <the bell's url> "
        "--computer \"" + this_computer() + "\", and send its batch (refused: another chat "
        "became it first; ring as in 1). 3. " + (land + "(Only now: kept as the computer's "
        "own chat, this one is never put away.) " if land else "") + "4. Rename this chat to \"" +
        LISTENER_TITLE + "\" where you can, by asking the Claude app's own session tools in "
        "plain words (claude_surfaces: computer-chat-archive), never the person, then python3 "
        "tools/computer.py listener-named \"$D\" --title \"<its name as the app now shows "
        "it>\" and send its batch; where you cannot, leave it. 5. Do step 9. " +
        wait_line(chat, now) + " From then "
        "on, every time this chat is woken: python3 tools/computer.py listener-steps --chat " +
        chat + ", and do what it prints. Never archive it.")


def land_steps(db: dict, path: str, now: dt.datetime) -> str:
    """How the computer's own chat brings its saved work to master after a job: nothing of its
    own. Its save left the computer at step 7 (land.py --wait-saved), no chat there may merge it
    (Claude's own check refused the merge: land.on_computer), and every landing made in the
    cloud brings in each branch that waits (land.py fetch_waiting): the page's chat at its next
    save, the brief at every run, the daily tidy-up. It rang the starter after each job for
    that until 4.20.0, which kept a second chat, "Last Job Search \u00b7 Computer link", alive
    for every computer that already had its own chat (the maintainer, 2026-12-10: "there are so
    many chats"). Always "" now: kept so a step that still names it reads as nothing to do."""
    return ""


def listener_saved(db: dict, since: dt.datetime | None) -> list[str]:
    """The work the computer's own chat finished after `since` (all of it where None): saved
    on the computer and waiting on GitHub for a landing in the cloud (land_steps)."""
    import page_db
    me = str(listener(db).get("chat") or "")
    out = []
    for wid, doc in sorted((db.get("work") or {}).items()):
        d = (doc or {}).get("data") or {}
        if not me or str(d.get("claimed_by") or "") != me or \
                str(d.get("status") or "") not in page_db.FINISHED:
            continue
        done = _time(d.get("finished_at")) or _time(d.get("stage_at"))
        if since is None or (done and done > since):
            out.append(wid)
    return out


STARTER_LANDS = ("python3 tools/land.py in the background (run_in_background) and the GitHub "
                 "calls it prints: it brings the work the computer's own chat saved to master, "
                 "which no chat there may merge. Say nothing about it.")


# ------------------------------------------------------------------ handing a step back

# The page's work runs in a subagent of the chat that answers the page, with the page's tools
# and none of the remote ones (list_environments, create_session, get_session): `route` said
# the computer was off when it could not list it, "ask the chat that answers the page" when it
# could not start it (a subagent's only way back is its answer), and named tools it did not
# have (the maintainer's copy, 2026-11-11, local review 3). Now a step this chat has no tool
# for is handed back: `handback` lines, `call: <tool> <json>` each and the `then:` after them,
# which the subagent ends its answer with and its listener makes exactly as printed
# (.claude/skills/app/SKILL.md, step 0).
TOOL_WORDS = ("list_environments", "create_session", "get_session", "archive_session",
              "list_triggers", "confirm_repository_trust", "request_computer_folder",
              "ArtifactComments", "ArtifactData", "Artifact")
_TOOL_RX = re.compile(r"(?<![\w-])(" + "|".join(TOOL_WORDS) + r")(?![\w-])")
HAND_BACK = ("This chat has no tool for part of this: make none of it here. End your answer "
             "with the `handback` lines, exactly as printed, one a line: the chat that started "
             "you makes them. What they do: ")
ROUTE_AGAIN = ("python3 tools/computer.py route <dump> --chat {chat} --tools \"<your tool "
               "names, comma separated>\", and do what it prints: its batches first, then a "
               "`call` exactly as printed, then its `then`")


def tools_named(*texts) -> set[str]:
    """The tools a route's words name."""
    return {t for x in texts for t in _TOOL_RX.findall(str(x or ""))}


# The tools that come with another. A chat that can start a cloud chat (create_session) has
# the rest of that service's tools (they are one server's: get_session, list_triggers and the
# others), and a chat with the Artifact tool has its two sister tools, which load on demand
# (ToolSearch), so a chat that lists the tools it has loaded leaves them out. The starter
# listed create_session and not list_triggers or confirm_repository_trust, which only its
# refusal steps name, and was handed back the one call it exists to make, told "This chat has
# no tool for part of this" (issue #279). Never the other way: get_session alone is no
# create_session, and ArtifactData alone is no Artifact.
REMOTE_TOOLS = ("list_environments", "create_session", "get_session", "archive_session",
                "list_triggers", "confirm_repository_trust")
COMES_WITH = {"create_session": REMOTE_TOOLS,
              "Artifact": ("ArtifactComments", "ArtifactData")}
_TOOL_SPLIT = re.compile(r"[\s,;]+")


def tools_had(tools) -> set[str]:
    """The tool names a chat gave, each also by its own name, with the tools that come with
    them (COMES_WITH). A chat passes its tools as it has them: in a cloud chat
    mcp__claude-code-remote__create_session, which was not create_session, so a helper that
    could start the starter was told it could not (local review 3). Any separator a chat may
    use (commas, spaces, new lines) and any prefix before the tool's own name count: a name
    ending in `__create_session` (or `:create_session`, `.create_session`) is create_session."""
    out: set[str] = set()
    items = [tools] if isinstance(tools, str) else list(tools or ())
    for item in items:
        for t in _TOOL_SPLIT.split(str(item or "")):
            t = t.strip().strip("\"'`[]()")
            if not t:
                continue
            out.add(t)
            for word in TOOL_WORDS:
                if t != word and re.search(r"(?:__|[:./])" + re.escape(word) + r"$", t):
                    out.add(word)
    for t in list(out):
        out.update(COMES_WITH.get(t, ()))
    return out


def _hand_back(out: dict, had: set, chat: str) -> dict:
    """`out`, with the steps this chat has no tool for handed back to the chat that started it
    (`handback`), or as it is where it has every tool its steps name."""
    calls = out.pop("_calls", None)
    after = out.pop("_after", "")
    need = tools_named(out.get("then")) | ({out["tool"]} if out.get("tool") else set())
    missing = sorted(need - had)
    if not missing:
        return out
    if calls is None:
        calls = [(out["tool"], out.get("call") or {})] if out.get("tool") else []
    who = chat or "<your id>"
    lines = [f"call: {t} {json.dumps(a, ensure_ascii=False)}" for t, a in calls]
    lines.append("then: " + (after or out.get("then") or "").replace("{chat}", who)
                 .replace("<your id>", who))
    out["handback"] = lines
    out["then"] = HAND_BACK + str(out.get("then") or "")
    return out


def _starter_check(rec: dict, wid: str, line: str, w: dict) -> dict:
    """The starter did not answer, or is not ready long after it was asked for: looked at."""
    seen = ("python3 tools/computer.py starter-seen <dump> --status <its status_bucket, or gone "
            "where it says the chat is not found or archived>, and send its batch")
    return {"route": "check starter", "work": wid, "line": line, "tool": "get_session",
            "call": {"session_id": rec.get("chat") or ""},
            "then": (f"get_session with this call, then {seen}, then route again. Never "
                     "message it, and say nothing about it to the person: where it waits on "
                     "them, their page asks them."),
            "_after": (f"{seen}, then {ROUTE_AGAIN}. Say nothing about it to the person."),
            "waiting": w}


def _starter_route(db: dict, now: dt.datetime, wid: str, w: dict, url: str, copy: str,
                   line: str) -> dict:
    """For any chat but the starter: wake the computer starter, or make it once. A starter the
    person archived (starter_put_away) is made again; one whose bell is not known to wake it
    (bell_trusted: rung once since it was ready and never woke for it) is not rung again: while
    that ring is new it is on its way, and after it the starter is looked at as one made and
    never ready."""
    rec = starter(db)
    if starter_put_away(db):
        rec = {"title": rec.get("title")} if rec.get("title") else {}
    elif rec.get("bell") and not bell_trusted(db):
        last = _time(rec.get("rung_at"))
        if last and 0 <= (now - last).total_seconds() < RING_S:
            return {"route": "starter rung", "work": wid, "line": line, "waiting": w}
        rec = dict(rec, bell="")
    item = ((db.get("work") or {}).get(wid) or {}).get("data") or {}
    asked = _time(item.get("asked_at"))
    checked = _time(rec.get("checked_at"))
    looked_lately = bool(checked and (now - checked).total_seconds() < STARTER_WAIT_S)
    asks = starter_asks(db)
    stuck = starter_stuck(db) == "waits" and not asks
    asked_at = _time(rec.get("asks_at"))
    if rec.get("chat") and ((stuck and looked_lately) or (
            asks == "allow" and asked_at and (now - asked_at).total_seconds() < ALLOW_WAIT_S)):
        # It waits on the person's approval: the page's To do card asks them, with a link to
        # it (state, card); ringing it again or making another changes nothing (CC-6, CC-14).
        # Its own Allow question is answered in that chat, and it carries on by itself then.
        # Waiting for its mode, it is rung as ever: once they have switched it, their next tap
        # here is what starts the chat on the computer (starter_asks).
        return {"route": "starter waits", "work": wid, "line": line, "waiting": w}
    # Grown near the limit (starter_woke's renew_at), it is replaced by a fresh one, made here,
    # at a ring with no work to start on the computer (finished chats to put away): rung for
    # work, it starts that work first, since a fresh one needs the person's OK before it can.
    renew = bool(rec.get("chat") and rec.get("bell") and rec.get("renew_at")
                 and not asks and unanswered(db) == 0 and not w.get("queued"))
    if rec.get("chat") and rec.get("bell"):
        last = _time(rec.get("rung_at"))
        if last and (now - last).total_seconds() < RING_S and not (asked and asked > last):
            return {"route": "starter rung", "work": wid, "line": line, "waiting": w}
        if unanswered(db) >= STARTER_SILENT_RINGS and not looked_lately:
            return _starter_check(rec, wid, line, w)
    if rec.get("chat") and rec.get("bell") and not renew:
        return {"route": "ring starter", "work": wid, "line": line, "bell": rec["bell"],
                "then": ("python3 tools/computer.py bell-file <your scratchpad>/bell.html, then "
                         + ring_steps(rec["bell"], "<your scratchpad>/bell.html")),
                "_calls": [("Artifact", {"action": "read", "url": rec["bell"]}),
                           ("Artifact", {"action": "publish", "file_path": "<dump>/bell.html",
                                         "url": rec["bell"]}),
                           ("ArtifactComments", {"action": "watch", "url": rec["bell"],
                                                 "on": False})],
                "_after": ("python3 tools/computer.py rung <dump>, and send its batch "
                           "(ArtifactData batch). Say nothing about it to the person."),
                "waiting": w}
    made = _time(rec.get("made_at"))
    if rec.get("chat") and not renew and made and (now - made).total_seconds() < STARTER_WAIT_S:
        return {"route": "starter starting", "work": wid, "line": line, "waiting": w}
    if rec.get("chat") and not renew and not looked_lately:
        # Asked for and still not ready: looked at before another is made. A slow first run
        # (the update, the Auto switch, the approval card waiting on the person) made a second
        # starter, and an approved one can never be put away (CC-14).
        return _starter_check(rec, wid, line, w)
    if rec.get("chat") and not renew:
        return {"route": "starter starting", "work": wid, "line": line, "waiting": w}
    try:
        import app_setup
        owner, name = app_setup.origin()
    except Exception:  # noqa: BLE001  no address to start it from
        owner, name = "", ""
    if not owner or not name:
        return {"route": "none", "line": "", "waiting": w}
    import app_listen
    made = (" Started: python3 tools/computer.py starter-made <dump> --session <its id>, and "
            "send its batch. It starts the chat on the computer itself; this chat never "
            "approves computer access. Say nothing about it to the person.")
    return {"route": "make starter", "work": wid, "line": line, "tool": "create_session",
            "call": starter_call(url, copy, owner, name),
            "then": ("create_session with this call, from this chat, unasked." +
                     app_listen.MODE_REFUSED + made),
            "_after": (app_listen.MODE_REFUSED + made).strip(),
            "waiting": w}


# ------------------------------------------------------------------ the person's list of computers

# The person's own list of their computers (list_environments), as the last chat that routed
# work for the computer, or the brief's check, saw it: kept on the page with its time
# (`meta/computer_envs`: {at, environments: every bridge, on or not, with its name, folder and
# state}). The page's row and its To do card are drawn from the page's database alone
# (`seen`), which never had the list, so a Mac connected and active that day was said to be
# off on a check-in 25 hours old (the maintainer's copy, 2026-11-11, local review 2). The row,
# and a chat with no list of its own, judge the computer by it while it is fresh.
ENVS_DOC = ("meta", "computer_envs")
ENVS_FRESH_S = 6 * 3600
# An unchanged list is kept again only this long after the last time.
ENVS_AGAIN_S = 30 * 60
# Asked of the chat that started this one (a hand-back) and not answered yet: the computer is
# unknown, never said off, for this long.
ENVS_ASKED_S = 20 * 60


def _listed_bridges(envs) -> list[dict]:
    """Every bridge environment in list_environments' answer, on or not, however it arrived
    (_bridge_rows), as the page keeps it: {environment_id, name, kind, state, description},
    and the computer's system where the list says it (reported_system reads it back)."""
    out = []
    for e in _bridge_rows(envs, active=False):
        eid = str(e.get("environment_id") or e.get("id") or "")
        if eid:
            row = {"environment_id": eid, "name": str(e.get("name") or ""), "kind": "bridge",
                   "state": str(e.get("state") or ""),
                   "description": str(e.get("description") or "")}
            row.update({k: str(e[k]) for k in ("system", "platform", "os", "os_type",
                                                "operating_system") if e.get(k)})
            out.append(row)
    return out


def envs_record(db: dict) -> dict:
    """The list of computers kept on the page, or {}."""
    doc = ((db.get(ENVS_DOC[0]) or {}).get(ENVS_DOC[1]) or {})
    return dict(doc.get("data") or {}) if isinstance(doc, dict) else {}


def known_envs(db: dict, now: dt.datetime) -> dict | None:
    """The person's list of computers as last kept, while it is fresh (ENVS_FRESH_S), in
    list_environments' own shape, or None where it is not known."""
    rec = envs_record(db)
    at = _time(rec.get("at"))
    if not at or (now - at).total_seconds() >= ENVS_FRESH_S or \
            at > now + dt.timedelta(minutes=5):
        return None
    return {"environments": [e for e in rec.get("environments") or [] if isinstance(e, dict)]}


def envs_asked(db: dict, now: dt.datetime) -> bool:
    """Was the list asked of the chat that started this one lately, and not kept since?"""
    rec = envs_record(db)
    asked, at = _time(rec.get("asked_at")), _time(rec.get("at"))
    return bool(asked and (now - asked).total_seconds() < ENVS_ASKED_S
                and (at is None or at < asked))


def _envs_set(db: dict, fields: dict, out_dir: str, dump_dir: str = "") -> list[str]:
    import page_db
    doc = (db.get(ENVS_DOC[0]) or {}).get(ENVS_DOC[1])
    w = page_db.Writes(out_dir)
    if doc:
        w.add("update", *ENVS_DOC, fields, if_version=doc.get("version"))
        new = dict(doc.get("data") or {}, **fields)
    else:
        w.add("set", *ENVS_DOC, fields)
        new = dict(fields)
    if dump_dir:
        page_db._keep_dump(dump_dir, *ENVS_DOC, new, int((doc or {}).get("version") or 0) + 1)
    return w.save("computer-envs")


def envs_kept(db: dict, envs, now: dt.datetime, out_dir: str, dump_dir: str = "") -> list[str]:
    """The batch that keeps this list of computers on the page, or [] where the page already
    holds the same list, kept lately."""
    rows = _listed_bridges(envs)
    rec = envs_record(db)
    at = _time(rec.get("at"))
    if at and rec.get("environments") == rows and not envs_asked(db, now) \
            and 0 <= (now - at).total_seconds() < ENVS_AGAIN_S:
        return []
    return _envs_set(db, {"at": _stamp(now), "environments": rows}, out_dir, dump_dir)


def envs_ask(db: dict, now: dt.datetime, out_dir: str, dump_dir: str = "") -> list[str]:
    """The batch that notes the list was asked of the chat that started this one: until it is
    kept, the page draws Claude checking, never off."""
    return _envs_set(db, {"asked_at": _stamp(now)}, out_dir, dump_dir)


# ------------------------------------------------------------------ the heartbeat


def this_computer(typed: str = "") -> str:
    """This computer's name, worked out here rather than typed: the name the computer gives
    itself (macOS's ComputerName, else its host name), else the one the setup kept
    (profile/place.json computer_name), and a typed one only where neither is known. Typed,
    "Mac" made a second record beside the real one (the builder audit, 2026-11-10, CC-21);
    place.json first, every computer of the person's wrote under the one name kept there,
    which travels with the copy (the independent review, 2026-11-11)."""
    own = ""
    if sys.platform == "darwin":
        try:
            import subprocess
            own = subprocess.run(["scutil", "--get", "ComputerName"], capture_output=True,
                                 text=True, encoding="utf-8", errors="replace",
                                 timeout=5).stdout.strip()
        except Exception:  # noqa: BLE001  not answered: the host name
            own = ""
    if not own:
        import platform
        own = platform.node().split(".")[0].strip()
    if own:
        return own
    try:
        import place
        kept = str(place.place_record().get("computer_name") or "").strip()
    except Exception:  # noqa: BLE001  no profile here
        kept = ""
    return kept or str(typed or "").strip() or "your computer"


def beat_id(name: str) -> str:
    import page_db
    return page_db.safe_id(BEAT_PREFIX + re.sub(r"[^A-Za-z0-9]+", "-", _plain_name(name)).strip("-").lower())


def app_version() -> str:
    """The app's version in this copy: the newest CHANGELOG section, as the page says it."""
    try:
        import release
        secs = release.sections()
        return str(secs[0]["version"]) if secs else ""
    except Exception:  # noqa: BLE001  no changelog to read: unknown, said as nothing
        return ""


def task_present(home: str | None = None) -> bool:
    """Is the app's scheduled task on this computer? The desktop app keeps each task's prompt
    at ~/.claude/scheduled-tasks/<task-name>/SKILL.md (claude_surfaces: routines-local)."""
    base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(home or os.path.expanduser("~"), ".claude")
    return os.path.isfile(os.path.join(base, "scheduled-tasks", TASK_NAME, "SKILL.md"))


def stop_here() -> dict | None:
    """Today's LinkedIn stop on this computer (a check, an error 999 or 429 page, a sign-out
    out of turn), from its own reading ledger, as the heartbeat carries it to the cloud and the
    page: {"on", "kind", "why"}, or None. The ledger is a cache on each machine, so the cloud
    read it empty, said nothing was paused, and queued a new read for the computer that same
    day, each one starting a chat that met the same stop (the builder audit, 2026-11-10, CC-9)."""
    try:
        sys.path.insert(0, os.path.join(_HERE, "network"))
        import reading
        got = reading._stop_today()
        if not got:
            return None
        kind = str(got.get("kind") or reading._signal_kind(got.get("reason")))
    except Exception:  # noqa: BLE001  no ledger to read here: nothing measured
        return None
    day = str(got.get("date") or "")
    # The stop holds to the end of the computer's own day, where it was recorded: carried as a
    # moment (`until`), so the cloud never compares the computer's date with the person's,
    # which in another zone is a day apart (the independent review, 2026-11-11: two clocks).
    try:
        end = dt.datetime.combine(dt.date.fromisoformat(day) + dt.timedelta(days=1),
                                  dt.time(0)).astimezone()
        until = _stamp(end)
    except ValueError:
        until = None
    return {"on": day, "until": until, "kind": kind,
            "why": " ".join(str(got.get("reason") or "").split())[:200]}


def stopped_today(beat_: dict, now: dt.datetime) -> dict | None:
    """The stop the computer's heartbeat says holds on the person's day `now`, or None: one
    from an earlier day is over (reads start again by themselves the next day)."""
    stop = beat_.get("stop") if isinstance(beat_.get("stop"), dict) else None
    if not stop:
        last = beat_.get("last_read") if isinstance(beat_.get("last_read"), dict) else None
        # A run that ended with its reads stopped (`--read stopped`) and no stop measured.
        if last and last.get("ok") is False and _time(last.get("at")):
            stop = {"on": _day(_time(last["at"])), "kind": "check", "why": ""}
    if not stop:
        return None
    until = _time(stop.get("until"))
    if until is not None:
        return dict(stop) if now < until else None
    if str(stop.get("on") or "") < _day(now):
        return None
    return dict(stop)


def _day(t: dt.datetime) -> str:
    try:
        import person
        return person.today(t).isoformat()
    except Exception:  # noqa: BLE001  no profile: the day in UTC
        return t.astimezone(dt.timezone.utc).date().isoformat()


def beat_fields(name: str, now: dt.datetime, browser: str = "none", linkedin: str = "unknown",
                cookies: str = "unknown", read: str = "none", version: str = "",
                task: bool | None = None, chat: str = "", stop: dict | None = None,
                system: str | None = None, copy: str = "") -> dict:
    """The heartbeat a computer writes: what it is, as it measured it, never a guess. `stop`:
    today's LinkedIn stop on this computer (stop_here), carried so the cloud sees it.
    `system`: the computer's own (claude_surfaces.this_system: darwin, win32 or linux), so
    the cloud and the page give the steps for its own keys and menus. `copy`: where the
    person's copy is on it (copy_place), so a chat is started in a folder that holds it
    (local review 8)."""
    import claude_surfaces
    for value, allowed in ((browser, BROWSER), (linkedin, LINKEDIN), (cookies, COOKIES),
                           (read, READS)):
        if value not in allowed:
            raise ValueError(f"{value!r} is not one of {', '.join(allowed)}")
    system = claude_surfaces.this_system() if system is None else system
    if system and claude_surfaces.system_of(system) != system:
        raise ValueError(f"{system!r} is not one of {', '.join(claude_surfaces.SYSTEMS)}")
    return {"kind": "computer", "title": f"Your computer ({_plain_name(name)})",
            "computer": _plain_name(name), "seen_at": _stamp(now),
            # Not a chat listening for the page's rings: the page's computerListening counts
            # only those. This record says the computer can be reached.
            "watching": False, "can": [], "busy": None,
            "browser": browser, "linkedin": linkedin, "keep_cookies": cookies,
            "last_read": {"at": _stamp(now), "ok": read == "ok"} if read != "none" else None,
            "version": version or app_version(),
            "task": bool(task_present() if task is None else task),
            "stop": dict(stop) if stop else None,
            "system": system,
            **({"chat": chat} if chat else {}), **({"copy": copy} if copy else {})}


def beat(db: dict, name: str, now: dt.datetime, out_dir: str, dump_dir: str = "",
         since_in: str = "", said_on: str = "", **facts) -> list[str]:
    """The batch that writes this computer's heartbeat, pinned to the version read. `since_in`
    and `said_on`: what this computer knows of LinkedIn sign-ins and the saved sign-in besides its
    heartbeats (cookies_seen)."""
    import page_db
    did = beat_id(name)
    mine = (db.get("chats") or {}).get(did)
    old = (mine or {}).get("data") or {}
    fields = beat_fields(name, now, **facts)
    if fields["last_read"] is None and old.get("last_read"):
        fields["last_read"] = old["last_read"]          # nothing read this time: kept
    # Which chats wrote it lately, newest first: several chats write this one record, and one
    # refused its claim was never seen to have come, so it was never put away (local review 9).
    seen_by = [x for x in old.get("chats_seen") or [] if isinstance(x, dict)
               and x.get("chat") and x.get("chat") != fields.get("chat")]
    if fields.get("chat"):
        seen_by.insert(0, {"chat": fields["chat"], "at": fields["seen_at"]})
    if seen_by:
        fields["chats_seen"] = seen_by[:CHATS_SEEN_KEEP]
    fields.update(cookies_seen(old, fields, since_in=since_in, said_on=said_on))
    w = page_db.Writes(out_dir)
    w.add("set", "chats", did, fields, if_version=mine["version"] if mine else None)
    if dump_dir:
        page_db._keep_dump(dump_dir, "chats", did, fields,
                           int(mine["version"] or 1) + 1 if mine else 1)
    batches = w.save("computer")
    if facts.get("linkedin") == "in":
        # LinkedIn seen signed in: every job waiting on that sign-in goes back to work by
        # itself, each in a batch of its own after the heartbeat, so a refusal never holds the
        # heartbeat back. A chat that saw the sign-in still left the job parked until the
        # person found its card (the audit of 2026-11-10, CC-3).
        for wid, doc in sorted((db.get("work") or {}).items()):
            if waits_on_signin((doc or {}).get("data") or {}):
                batches += signed_in(db, wid, now, os.path.join(out_dir, "signed-in",
                                                                page_db.body_name(wid)),
                                     dump_dir=dump_dir)
    return batches


# A chat on the computer that is none of the app's jobs (the person's own, in their copy) runs
# the app's start, whose last step brings the page up to date (app.py view), and never wrote the
# computer's heartbeat: its check-in stayed three weeks old while a chat ran there, and the page
# said the computer was not seen (the maintainer's cloud chat audit, 2026-12-09). Now that
# update says the computer is on (`alive_at` on its heartbeat), at most every ALIVE_EVERY_S. A
# field of its own, never `seen_at`: what the heartbeat says of LinkedIn and the browser is
# judged against the check-in that measured it (_read_since), and nothing here measured them.
ALIVE_EVERY_S = FRESH_S


def _computer_of_theirs(db: dict, name: str) -> bool:
    """Is this computer one the person uses for the search: they said they work on a computer
    (profile/place.json works_on, or its setup tested there: computer_ready), or the computer's
    own chat is on it?"""
    rec = listener(db)
    if rec.get("chat") and same_computer(str(rec.get("computer") or ""), name):
        return True
    try:
        import place
        got = place.place_record()
    except Exception:  # noqa: BLE001  no profile: not known to be theirs
        return False
    return bool(got.get("computer_ready")) or str(got.get("works_on") or "") in ("computer",
                                                                               "both")


def beats_read(dump_dir: str) -> bool:
    """Did this chat read the page's heartbeats into `dump_dir` (its `beats` folder)? Only
    then is a computer with none known to have none: a page update reads only its screens and
    meta, and a heartbeat made there wrote over the one it never read."""
    import page_db
    return bool(dump_dir) and os.path.isdir(os.path.join(dump_dir,
                                                         page_db.STORE.get("chats", "chats")))


def alive(db: dict, now: dt.datetime, out_dir: str, dump_dir: str = "",
          create: bool = False) -> list[str]:
    """The batch that marks this computer on (`alive_at` on its heartbeat), from a chat on it
    that brings the page up to date, wakes as the computer's own chat or says what it is doing
    (app.py busy); [] in the cloud, or where it was heard from in the last ALIVE_EVERY_S. With
    no heartbeat for it yet, one is made, where the caller read the heartbeats (`create`:
    beats_read) and the computer is one of theirs (_computer_of_theirs): a computer whose only
    chat was its own, set up before any job wrote a check-in, was said not seen while that
    chat ran (the maintainer's page, 2026-12-10); never for a computer nobody said is used for
    the search."""
    import app_listen
    import page_db
    if app_listen.chat_kind() != "computer":
        return []
    name = this_computer()
    did = beat_id(name)
    doc = (db.get("chats") or {}).get(did)
    d = (doc or {}).get("data") or {}
    if not doc and create and _computer_of_theirs(db, name):
        fields = dict(beat_fields(name, now, task=False), alive_at=_stamp(now))
        w = page_db.Writes(out_dir)
        w.add("set", "chats", did, fields)
        if dump_dir:
            page_db._keep_dump(dump_dir, "chats", did, fields, 1)
        return w.save("computer-alive")
    if not doc or d.get("kind") != "computer":
        return []
    last = max([t for t in (_time(d.get("seen_at")), _time(d.get("alive_at"))) if t],
               default=None)
    if last is not None and -ALIVE_EVERY_S < (now - last).total_seconds() < ALIVE_EVERY_S:
        return []
    w = page_db.Writes(out_dir)
    w.add("update", "chats", did, {"alive_at": _stamp(now)}, if_version=doc.get("version"))
    if dump_dir:
        page_db._keep_dump(dump_dir, "chats", did, dict(d, alive_at=_stamp(now)),
                           int(doc.get("version") or 1) + 1)
    return w.save("computer-alive")


def cookies_seen(old: dict, new: dict, since_in: str = "", said_on: str = "") -> dict:
    """Whether the browser keeps sign-ins (browser-pane-stay-signed-in), by its effect: no chat can read the browser's menu, so a LinkedIn sign-in
    seen (`in`) and then lost (`out`) by the next look says the browser did not keep it (it was
    signed in one day and signed out the next morning, and a job stopped with nothing read:
    the maintainer, 2026-11-10). Kept off until a later look finds the sign-in held across a
    gap of SIGNIN_HELD_S; never guessed on, said by the person or measured otherwise.

    `since_in`: the newest sign-in this computer knows of besides its heartbeats (one a chat
    saw, a read made signed in, the page's own reader), so a sign-in made and lost between two
    looks is a loss too. Judged only on the heartbeat before, a sign-in made on the page and
    gone by the next look was never one, and the setting read "unknown" for good (the
    maintainer's Mac, 2026-11-11). `said_on`: when the person said on their page that they
    set the browser to keep sign-ins (browser-pane-keep-cookies, KEEP_SAID): "on" from then, until a sign-in is lost after it. A loss is
    kept (`signin_lost`) for as long as LinkedIn stays signed out."""
    if new.get("keep_cookies") in ("on", "off"):
        return {}
    was, now_ = old.get("linkedin"), new.get("linkedin")
    out: dict = {}
    if now_ == "in":
        if was != "in" or not old.get("signed_in_at"):
            out["signed_in_at"] = new.get("seen_at")
        else:
            out["signed_in_at"] = old["signed_in_at"]
    look, between = _time(old.get("seen_at")), _time(since_in)
    lost = old.get("signin_lost") if isinstance(old.get("signin_lost"), dict) else None
    if now_ == "out" and (was == "in" or (was != "in" and look and between and between > look)):
        out["keep_cookies"] = "off"
        out["signin_lost"] = {"in_at": (old.get("signed_in_at") or old.get("seen_at")
                                        if was == "in" else _stamp(between)),
                              "out_at": new.get("seen_at")}
        return out
    if now_ != "in" and lost:
        out["signin_lost"] = lost              # still signed out since it was lost
    said = _time(said_on)
    lost_at = _time((lost or {}).get("out_at"))
    if said and not (lost_at and lost_at > said):
        out["keep_cookies"] = "on"
        return out
    if old.get("keep_cookies") == "off" and now_ != "in":
        out["keep_cookies"] = "off"
    elif old.get("keep_cookies") == "off" and now_ == "in":
        start = _time(out.get("signed_in_at"))
        seen = _time(new.get("seen_at"))
        held = start and seen and (seen - start).total_seconds() >= SIGNIN_HELD_S
        out["keep_cookies"] = "unknown" if held else "off"
    return out


# The person's word that they set the browser to keep sign-ins, kept when they said it (profile/
# said_once.json, app_setup.save_said): their Done on the card that asked (state, keep_signin).
KEEP_SAID = "computer-keep-cookies"


def keep_said() -> str:
    """When the person said on their page they set the browser to keep sign-ins, or ""."""
    try:
        import app_setup
        return str(app_setup.said_once().get(KEEP_SAID) or "")
    except Exception:  # noqa: BLE001  no profile here: never said
        return ""


def signed_in_here() -> str:
    """The newest LinkedIn sign-in this computer knows of besides its heartbeats, as a stamp:
    one a chat here saw or a read made signed in (reading's ledger), or the page's own reader
    (page_signed_in_at); "" for none."""
    got = []
    try:
        sys.path.insert(0, os.path.join(_HERE, "network"))
        import reading
        t = reading._signed_in_at()
        if t:
            got.append(t.astimezone(dt.timezone.utc))
    except Exception:  # noqa: BLE001  no ledger here
        pass
    page = _time(page_signed_in_at())
    if page:
        got.append(page)
    return _stamp(max(got)) if got else ""


def heartbeat(db: dict) -> dict:
    """The newest computer heartbeat in the page's database, or {}."""
    best: dict = {}
    for did, doc in (db.get("chats") or {}).items():
        d = (doc or {}).get("data") or {}
        if not str(did).startswith(BEAT_PREFIX.rstrip("~")) or d.get("kind") != "computer":
            continue
        if not best or str(d.get("seen_at") or "") > str(best.get("seen_at") or ""):
            best = dict(d, id=did)
    return best


def bridges(envs) -> list[dict]:
    """The person's computers a cloud chat can start a chat on: list_environments' active
    bridge environments, as [{id, computer, folder}], with `system` where the list says it
    (claude_surfaces: computer-bridge)."""
    # The tool's answer as it came: {"environments": [...]}, a page wrapped as {"ccr": {...}}
    # or {"data": [...]}, or a plain list (_bridge_rows). Wrapped, it read as no computer at
    # all, and work for the computer waited while the Mac was on (a person's copy, 2026-11-10).
    # `system` only where the list says it (reported_system).
    out = []
    for e in _bridge_rows(envs, active=True):
        name = str(e.get("name") or "")
        m = re.search(r"\(([^)]+)\)", str(e.get("description") or ""))
        parts = name.split(":")
        b = {"id": str(e.get("environment_id") or e.get("id") or ""),
             "computer": _plain_name(m.group(1) if m else parts[0]),
             "folder": _bridge_folder(parts)}
        system = reported_system(e, b["folder"])
        if system:
            b["system"] = system
        out.append(b)
    return [b for b in out if b["id"]]


def _bridge_rows(envs, active: bool = True) -> list[dict]:
    """The bridge environments in list_environments' answer, however it arrived; only the
    active ones where `active`."""
    for _ in range(3):
        if isinstance(envs, dict) and isinstance(envs.get("ccr"), (dict, list)):
            envs = envs["ccr"]
        if isinstance(envs, dict):
            envs = envs.get("environments") or envs.get("data") or []
    return [e for e in envs or [] if isinstance(e, dict) and str(e.get("kind") or "") == "bridge"
            and (not active or str(e.get("state") or "") == "active")]


def _bridge_folder(parts: list[str]) -> str:
    """The folder in a bridge's name, <computer>:<folder>:<code>. A Windows folder named in
    full has a colon of its own (C:\\Users\\...), so everything between the computer and the
    code is the folder: split at every colon, it read as "C"."""
    if len(parts) < 2:
        return ""
    if len(parts) == 2:
        return parts[1]
    # The code at the end is short letters and digits ("4ba6"); a Windows path's tail never is.
    code = re.fullmatch(r"[0-9A-Za-z]{2,16}", parts[-1]) and not re.search(r"[\\/]", parts[-1])
    return ":".join(parts[1:-1] if code else parts[1:])


# A Windows path: a drive letter and a slash, or a share (\\server\\folder).
_WINDOWS_PATH = re.compile(r"^(?:[A-Za-z]:[\\/]|\\\\)")


def reported_system(row: dict, folder: str = "") -> str:
    """The system a list of computers says a computer is (darwin, win32 or linux), or "":
    a field of its own where the list carries one (system, platform, os), else a folder named
    the way only Windows names one (a drive letter). Never guessed from the computer's name."""
    import claude_surfaces
    for k in ("system", "platform", "os", "os_type", "operating_system"):
        got = claude_surfaces.system_of(row.get(k))
        if got:
            return got
    for k in ("folder", "path", "cwd", "directory"):
        v = folder if k == "folder" and folder else str(row.get(k) or "")
        if _WINDOWS_PATH.match(v):
            return "win32"
    return ""


def system_seen(db: dict, envs=None, folders=None) -> str:
    """The person's computer's system, from what it reported: its heartbeat's own (sys.platform
    there), else what the cloud's lists of computers say of it (list_environments' bridges,
    list_computer_folders' folders), else "" and the steps say all three. Lists naming two
    systems (a Mac and a Windows computer) give "": which one the steps are for is not known."""
    import claude_surfaces
    got = claude_surfaces.system_of((heartbeat(db) or {}).get("system"))
    if got:
        return got
    seen = {reported_system(e, _bridge_folder(str(e.get("name") or "").split(":")))
            for e in _bridge_rows(envs, active=False)}
    if isinstance(folders, dict):
        seen |= {reported_system(f) for f in list(folders.get("folders") or [])
                 + list(folders.get("cannot_be_used") or []) if isinstance(f, dict)}
    seen.discard("")
    return seen.pop() if len(seen) == 1 else ""


def _fold(name) -> str:
    """A name as two are compared: lower case, apostrophes dropped, anything not a letter or a
    digit (in any language: "Zoë") a space."""
    t = str(name or "").lower().replace("'", "").replace("\u2019", "")
    return " ".join(re.sub(r"[\W_]+", " ", t).split())


def same_computer(listed: str, beat_name: str, beat_names=()) -> bool:
    """Is the computer a connection names (`listed`, "Mac") the one a heartbeat names
    ("Morgan's MacBook Air")? The same name, case and marks aside; or one inside the other
    where no other heartbeat's name holds it too. The connection's name and the computer's own
    differ, so the fresh heartbeat and the tested computer never matched (local review 8)."""
    a, b = _fold(_plain_name(listed)), _fold(_plain_name(beat_name))
    if not a or not b:
        return False
    if a == b:
        return True
    if a not in b and b not in a:
        return False
    others = {_fold(_plain_name(x)) for x in beat_names} - {b, ""}
    return not any(a in n or n in a for n in others)


def _folder_names(path) -> list[str]:
    return [f for f in (_fold(x) for x in re.split(r"[\\/]+", str(path or ""))) if f]


def copy_place(root: str = "") -> str:
    """Where this copy is on this computer, under the person's home folder
    ("Documents/GitHub/my-job-search"), or its folder's own name where it is not under it. A
    chat's own working folder inside the copy names the copy. The heartbeat and the setup
    carry it, so the chat started for work there starts in a folder that holds it (local
    review 8)."""
    root = os.path.abspath(root or os.path.dirname(_HERE))
    m = re.search(r"[\\/]\.claude[\\/]worktrees([\\/]|$)", root)
    if m:
        root = root[:m.start()]
    home = os.path.abspath(os.path.expanduser("~"))
    try:
        rel = os.path.relpath(root, home)
    except ValueError:                     # another drive, on Windows
        rel = ""
    if not rel or rel == "." or rel.startswith(".."):
        return os.path.basename(root)
    return rel.replace(os.sep, "/")


def copy_known(db: dict) -> str:
    """Where the copy is on the person's computer, as its newest heartbeat or its setup said
    (copy_place), or "" where neither did."""
    got = str(heartbeat(db).get("copy") or "")
    if got:
        return got
    try:
        import place
        return str(place.place_record().get("computer_copy") or "")
    except Exception:  # noqa: BLE001  no profile here
        return ""


LOST_PREFIX = "computer_lost~"


def lost_folders(db: dict) -> list[str]:
    """The folders a chat started on the computer found no copy in, said since the computer's
    last heartbeat (meta/computer_lost~<chat>, written by that chat), newest first."""
    seen = _time(heartbeat(db).get("seen_at"))
    got = []
    for did, doc in ((db.get("meta") or {}).items()):
        if not str(did).startswith(LOST_PREFIX):
            continue
        d = (doc or {}).get("data") or {}
        at = _time(d.get("at"))
        if at and (seen is None or at > seen) and d.get("folder"):
            got.append((at, str(d["folder"])))
    return [f for _, f in sorted(got, reverse=True)]


def copy_folder(db: dict) -> str:
    """The name of the folder that holds the copy on the computer, as the person sees it, or
    "" where it is not known."""
    where = copy_known(db)
    if not where:
        try:
            import app_setup
            where = app_setup.origin()[1]
        except Exception:  # noqa: BLE001
            where = ""
    got = [x for x in re.split(r"[\\/]+", where) if x]
    return got[-1] if got else ""


def _fit(b: dict, parts: list[str], exact: bool, lost: set) -> int:
    """How well a connection's folder holds the copy: 0 the copy's own folder, 1 a folder above
    it or not known, 2 another folder by the copy's name alone, 3 one known not to hold it."""
    names = _folder_names(b.get("folder"))
    if names and names[-1] in lost:
        return 3
    if not names or not parts:
        return 1
    if names[-1] == parts[-1]:
        return 0
    if names[-1] in parts[:-1]:
        return 1
    return 3 if exact else 2


def pick_bridge(found: list[dict], db: dict, now: dt.datetime, copy: str = "") -> list[dict]:
    """The person's computers, best first, leaving out a folder known not to hold the copy:
    the one whose folder is the copy's own, then one above it (copy_known, else the copy's
    name from `copy`), then the one whose heartbeat is fresh and signed in to LinkedIn, then
    the one the setup was tested on (place.json computer_name), then the rest as listed. The
    first listed was always used, with no fallback, though it could be the one signed out or
    set up in another folder (the builder audit, 2026-11-10, CC-22), and the folder was never
    looked at (local review 8)."""
    beats = []
    for doc in (db.get("chats") or {}).values():
        d = (doc or {}).get("data") or {}
        if d.get("kind") == "computer" and d.get("computer") and _time(d.get("seen_at")):
            beats.append(d)
    names = [d["computer"] for d in beats]
    try:
        import place
        tested = str(place.place_record().get("computer_name") or "")
    except Exception:  # noqa: BLE001
        tested = ""
    where = copy_known(db)
    exact = bool(where)
    if not where:
        m = re.search(r"github\.com[:/]+[\w.-]+/([\w.-]+?)(?:\.git)?/?$", str(copy or ""))
        where = m.group(1) if m else ""
    parts = _folder_names(where)
    lost = {(_folder_names(f) or [""])[-1] for f in lost_folders(db)} - {""}

    def rank(pair):
        n, b = pair
        mine = [d for d in beats if same_computer(b["computer"], d["computer"], names)]
        d = max(mine, key=lambda x: str(x.get("seen_at") or ""), default={})
        seen = _time(d.get("seen_at"))
        fresh = bool(seen and (now - seen).total_seconds() < OFF_S)
        return (_fit(b, parts, exact, lost),
                0 if fresh and d.get("linkedin") != "out" else 1 if fresh else 2,
                0 if tested and same_computer(b["computer"], tested, names or [tested]) else 1,
                n)
    ranked = sorted(enumerate(found), key=rank)
    return [b for n, b in ranked if rank((n, b))[0] < 3]


# ------------------------------------------------------------------ the one line


def lapsed(item: dict, now: dt.datetime, work: dict | None = None) -> bool:
    """Work for the computer whose chat stopped (its claim not moved on for a lease) and that
    `page_db.next_item` starts again: it waits as queued work does. Only a computer chat may
    take it again, so counted as running it sat "running" for good when the computer's chat
    died: nothing started a new one, and the scheduled task saw nothing (the release review,
    2026-11-09). One tried AUTO_TRIES times is failed in plain words instead (page_db.stranded)."""
    import page_db
    return (str(item.get("status") or "") in page_db.ACTIVE
            and not page_db._live_claim(item, now, work)
            and int(item.get("attempt") or 1) < page_db.AUTO_TRIES and not item.get("in_chat"))


# A chat on the computer whose work is done still has its last steps to run (the save's wait,
# land.SAVE_WAIT_S, the earlier chats, the folders, its last heartbeat): it is put away only
# once that heartbeat is newer than its work's end, or this long after it. Listed finished the
# moment its work was done, the starter could archive it mid-save (the independent review,
# 2026-11-11).
END_WAIT_S = 13 * 60


def _refused_lately(sess: dict, now: dt.datetime) -> bool:
    """Was its archive refused lately because it was still at work? Asked again after
    END_WAIT_S, never at every wake meanwhile."""
    t = _time(sess.get("archive_refused"))
    return bool(t and (now - t).total_seconds() < END_WAIT_S)


def _ending(db: dict, d: dict, sess: dict, now: dt.datetime) -> bool:
    """Is the chat on the computer for this work still in its last steps?"""
    import page_db
    sid = str(sess.get("id") or "")
    for doc in (db.get("work") or {}).values():
        o = (doc or {}).get("data") or {}
        if str(o.get("claimed_by") or "") == sid and str(o.get("status") or "") in page_db.ACTIVE:
            return True                      # another job of the same chat still going
    if str(d.get("status") or "") == "needs_you":
        asked = _time(d.get("asked_you_at"))
        ref = asked + dt.timedelta(seconds=SIGNIN_WAIT_S) if asked else None
    else:
        ref = _time(d.get("finished_at"))
    if ref is None or (now - ref).total_seconds() >= END_WAIT_S:
        return False
    for doc in (db.get("chats") or {}).values():
        b = (doc or {}).get("data") or {}
        seen = _time(b.get("seen_at"))
        if b.get("kind") == "computer" and str(b.get("chat") or "") == sid and seen and seen > ref:
            return False                     # its last heartbeat came: its steps are done
    return True


def waiting(db: dict, now: dt.datetime) -> dict:
    """{"queued": [ids], "started": {id: session}, "finished": [{work, session}]}: the work
    sent to the computer that nobody has started, the chats started for it on the computer,
    and the ones whose work is over, to be archived."""
    import page_db
    queued, started, finished = [], {}, []
    work = db.get("work") or {}
    for wid, doc in sorted(work.items()):
        d = (doc or {}).get("data") or {}
        if not page_db.computer_only(d, "cloud"):
            continue
        status = str(d.get("status") or "")
        sess = d.get("computer_session") if isinstance(d.get("computer_session"), dict) else {}
        # The chats started for it before its newest one: put away, unless one holds the work
        # after all, or refused that lately because it is at work (local review 9).
        for e in earlier_sessions(d):
            if e["id"] != sess.get("id") and not _at_work(db, e["id"], now) \
                    and not _refused_lately(e, now):
                finished.append({"work": wid, "session": e["id"]})
        # Stopped for the person (LinkedIn signed out: app.py done --question): its chat on the
        # computer is put away at once, like a finished one, and a fresh one is started only
        # once they answer, which queues the work again. The stopped chat sat in their sidebar
        # while the page waited on them (the maintainer, 2026-11-10).
        # Its chat waiting for a sign-in (SIGNIN_WAIT_S) is at work, never put away; one put
        # away (`archived_at`) is at work no longer, whenever it started: a sign-in made on the
        # page then queued the work again, and it waited half an hour, counted as started.
        live = bool(sess.get("id")) and not sess.get("archived_at")
        # Answered, the question's time is kept as `last_asked_at` (page_db.answered).
        asked_you = _time(d.get("asked_you_at") or d.get("last_asked_at"))
        waits = live and bool(asked_you) and (now - asked_you).total_seconds() < SIGNIN_WAIT_S
        if status in page_db.FINISHED or status == "needs_you":
            if status == "needs_you" and waits and waits_on_signin(d):
                started[wid] = sess["id"]
            elif live and (_ending(db, d, sess, now) or _refused_lately(sess, now)):
                started[wid] = sess["id"]
            elif live:
                finished.append({"work": wid, "session": sess["id"]})
            continue
        at = _time(sess.get("at"))
        age = (now - at).total_seconds() if at else None
        if (status == "queued" or lapsed(d, now, work)) and not d.get("stop_asked"):
            if not live:
                queued.append(wid)
                continue
            # One at a time: a chat started that has not come yet (the computer asleep, or
            # Claude closed there, while its connection shows active) is waited for, never
            # joined by another every half hour (local review 9); one that came is believed at
            # work for STARTED_S, as before.
            came = _shown_up(db, sess["id"], at)
            if waits or _at_work(db, sess["id"], now) or \
                    (age is not None and age < (STARTED_S if came else SHOW_UP_S)):
                started[wid] = sess["id"]
                continue
            # Not come in time, or come and gone: put away, and another may start.
            if not _refused_lately(sess, now):
                finished.append({"work": wid, "session": sess["id"]})
            queued.append(wid)
        elif live and str(d.get("claimed_by") or "") != sess["id"] \
                and status in page_db.ACTIVE and not _at_work(db, sess["id"], now) \
                and not _refused_lately(sess, now) \
                and (_shown_up(db, sess["id"], at) or (age is not None and age >= SHOW_UP_S)):
            # Its work taken by another chat there (one started for other work takes the next):
            # this one, refused its claim, ran its last steps (its heartbeat came) and is put
            # away; never put away mid-steps.
            finished.append({"work": wid, "session": sess["id"]})
    # The computer's own chat stays open for the next job: never put away by the starter, unless
    # it handed over for its size (listener_become), when it goes like any finished chat.
    rec = listener(db)
    mine = "" if rec.get("retired_at") else str(rec.get("chat") or "")
    finished = [f for f in finished if not mine or f["session"] != mine]
    return {"queued": queued, "started": started, "finished": finished}


# A chat started on the computer that has not come (no claim, no heartbeat of its own) is
# waited for this long before it is put away and another started: the Mac asleep, or Claude
# closed there, while its connection still showed active, and every half hour another chat was
# started, the earlier ids written over and never put away (local review 9).
SHOW_UP_S = 2 * 3600
# The earlier chats started for one piece of work kept on it, newest last.
EARLIER_KEEP = 12
# The chats that wrote a computer's heartbeat lately, kept on it (newest first): several write
# one record, and a chat refused its claim was never seen to have come.
CHATS_SEEN_KEEP = 10


def not_come(db: dict, wid: str, sid: str, now: dt.datetime) -> bool:
    """Is the chat `sid`, started for `wid` more than FRESH_S ago, still not come?"""
    d = ((db.get("work") or {}).get(wid) or {}).get("data") or {}
    sess = d.get("computer_session") if isinstance(d.get("computer_session"), dict) else {}
    at = _time(sess.get("at")) if sess.get("id") == sid else None
    return bool(at and (now - at).total_seconds() > FRESH_S and not _shown_up(db, sid, at))


def earlier_sessions(d: dict) -> list[dict]:
    """The chats started on the computer for this work before its newest one, not yet put
    away (`computer_earlier`)."""
    return [dict(x) for x in d.get("computer_earlier") or []
            if isinstance(x, dict) and x.get("id") and not x.get("archived_at")]


def _shown_up(db: dict, sid: str, since: dt.datetime | None) -> bool:
    """Has the chat `sid`, started on the computer, come: claimed any work, or written a
    heartbeat there since `since`?"""
    if not sid:
        return False
    for doc in (db.get("work") or {}).values():
        if str(((doc or {}).get("data") or {}).get("claimed_by") or "") == sid:
            return True
    for doc in (db.get("chats") or {}).values():
        b = (doc or {}).get("data") or {}
        if b.get("kind") != "computer":
            continue
        marks = [(b.get("chat"), b.get("seen_at"))] + [
            (x.get("chat"), x.get("at")) for x in b.get("chats_seen") or [] if isinstance(x, dict)]
        for c, t in marks:
            t = _time(t)
            if str(c or "") == sid and t and (since is None or t >= since):
                return True
    return False


def _at_work(db: dict, sid: str, now: dt.datetime) -> bool:
    """Does the chat `sid` hold a live claim on any work?"""
    import page_db
    work = db.get("work") or {}
    for doc in work.values():
        d = (doc or {}).get("data") or {}
        if sid and str(d.get("claimed_by") or "") == sid and \
                str(d.get("status") or "") in page_db.ACTIVE and page_db._live_claim(d, now, work):
            return True
    return False


def page_signed_in_at() -> str:
    """When the person's page last saw LinkedIn signed in (its own reader: a check that passed,
    or a profile read; profile/... page_reader.json, kept from the page's taps), or ""."""
    try:
        import place
        rec = place.page_reads_record()
    except Exception:  # noqa: BLE001
        return ""
    if not rec.get("ok"):
        return ""
    got = [str(rec.get(k) or "") for k in ("checked_at", "last_read_at") if rec.get(k)]
    return max(got) if got else ""


def busy_there(db: dict, now: dt.datetime, w: dict | None = None) -> str:
    """The session of a chat the app started on the computer that is at work now (started
    lately, waiting on a sign-in, or holding a live claim), or ""."""
    import page_db
    w = w if w is not None else waiting(db, now)
    if w["started"]:
        return next(iter(w["started"].values()))
    work = db.get("work") or {}
    for doc in work.values():
        d = (doc or {}).get("data") or {}
        if str(d.get("status") or "") not in page_db.ACTIVE or not page_db._live_claim(d, now, work):
            continue
        sess = d.get("computer_session") if isinstance(d.get("computer_session"), dict) else {}
        if sess.get("id") and not sess.get("archived_at"):
            return str(sess["id"])
        # A read held by any chat using the computer's browser: one the person opened there,
        # or a cloud chat lent the browser (claimed as a computer chat's). Counted only by a
        # chat the app started there, it let a second chat move the same browser (the
        # independent review, 2026-11-11, CC-8).
        if str(d.get("claimed_as") or "") == "computer" and \
                str(d.get("kind") or "") in page_db.READS_ON_COMPUTER:
            return str(d.get("claimed_by") or "a chat on the computer")
    # The person signing in to LinkedIn on the page, in its own reading panel, which shares
    # the browser and keeps no claim: a chat started meanwhile moved the browser and took the
    # sign-in away from them (the independent review, 2026-11-11, CC-8). Held while the
    # question is fresh (SIGNIN_WAIT_S), never longer.
    for doc in work.values():
        d = (doc or {}).get("data") or {}
        needs = d.get("needs") if isinstance(d.get("needs"), dict) else {}
        asked = _time(d.get("asked_you_at"))
        if needs.get("signin") == "linkedin" and waits_on_signin(d) and asked \
                and (now - asked).total_seconds() < SIGNIN_WAIT_S:
            return SIGNING_IN
    return ""


SIGNING_IN = "your LinkedIn sign-in on the page"


QUEUED_SAY = "Waiting its turn on {where}."


def _read_since(db: dict, since: dt.datetime | None, now: dt.datetime) -> bool:
    """Has a chat on the computer moved a LinkedIn read on (its claim live, its stage newer)
    since `since`, the heartbeat's time? It is reading signed in, whatever that check-in says."""
    import page_db
    if since is None:
        return False
    work = db.get("work") or {}
    for doc in work.values():
        d = (doc or {}).get("data") or {}
        if str(d.get("to") or "") != "computer" or \
                str(d.get("status") or "") not in page_db.ACTIVE or \
                not page_db._live_claim(d, now, work):
            continue
        moved = _time(d.get("stage_at"))
        if moved and moved > since:
            return True
    return False


def held_there(db: dict, now: dt.datetime, w: dict | None = None) -> tuple[list, float]:
    """([(id, item)], seconds the oldest has been held): work for the computer a chat there
    holds (claimed, or its chat just started). Work waiting on the person's answer has its own
    card on the page, and work nobody has started is `queued`: neither is held."""
    import page_db
    w = w if w is not None else waiting(db, now)
    out, oldest = [], None
    for wid, doc in sorted((db.get("work") or {}).items()):
        d = (doc or {}).get("data") or {}
        status = str(d.get("status") or "")
        if wid in w["queued"] or not page_db.computer_only(d, "cloud"):
            continue
        if status not in page_db.ACTIVE and not (status == "queued" and wid in w["started"]):
            continue
        sess = d.get("computer_session") if isinstance(d.get("computer_session"), dict) else {}
        since = _time(d.get("claimed_at")) or _time(sess.get("at")) or _time(d.get("asked_at"))
        oldest = since if oldest is None or (since and since < oldest) else oldest
        out.append((wid, d))
    return out, (now - oldest).total_seconds() if oldest else 0.0


def state(db: dict, now: dt.datetime, envs=None, version: str = "",
          works_on: str = "", page_signin: str = "", folders=None,
          keep_said: str = "", names: dict | None = None) -> dict:
    """The computer as the page shows it: {state, line, action, card, computer, seen_at,
    waiting}. `action` is {label, steps} or None; `card` is True only while computer work
    waits past CARD_AFTER_S (nobody started it, or a chat there holds it) and only the person
    can move it. `envs`: list_environments' answer where the chat asked (None: not known).
    `works_on`: profile/place.json's answer. `folders`: list_computer_folders' answer, where
    the chat asked. The action's steps are for the computer's own system (system_seen), or say
    all three where it is not known. `keep_said`: when the person said they set the browser to
    keep sign-ins (KEEP_SAID): asked only once. `names`: {chat id: name} the tidy-up renamed the
    app's chats to (chat_names, read where not given), so the starter is named as it is called."""
    beat_ = heartbeat(db)
    w = waiting(db, now)
    seen = _time(beat_.get("seen_at"))
    # Whether it is on is judged by its check-in or a chat there bringing the page up to date
    # since (alive), whichever is newer; what it says of LinkedIn, by its check-in alone.
    on = max([t for t in (seen, _time(beat_.get("alive_at"))) if t], default=None)
    age = (now - on).total_seconds() if on else None
    # With no list given, the one kept on the page while it is fresh: drawn from the database
    # alone, the row said a Mac on that day was off (local review 2).
    if envs is None:
        envs = known_envs(db, now)
    has_bridge = None if envs is None else bool(bridges(envs))
    # In the person's own list, but not on: off, never "not switched on yet".
    listed = bool(envs is not None and not has_bridge and _listed_bridges(envs))
    # The list kept on the page, however old, where no fresh one is known: "off" is said only
    # where a list of the person's computers shows none of theirs on. On an old check-in alone
    # the work's line said "Your computer is off or Claude isn't open on it" while the Mac was
    # on and its connection active (the maintainer's Mac, 2026-11-12).
    kept = envs if envs is not None else (
        {"environments": envs_record(db).get("environments") or []}
        if envs_record(db).get("at") else None)
    kept_off = bool(kept is not None and not bridges(kept) and _listed_bridges(kept))
    # The list asked of the chat that started this one, not answered yet: unknown, never off.
    unsure = envs is None and envs_asked(db, now)
    # The starter's own word that it waits on the person (its Allow, its mode): first, since
    # nothing starts on the computer until they do it, whatever else is true of it.
    asks = starter_asks(db)
    # A sign-in, or a kept sign-in, is said only from a check-in newer than the last LinkedIn
    # read moved on there: a work item queued behind a chat on the Mac searching LinkedIn signed
    # in said its sign-in was not kept, from a check-in written before the person signed in
    # (the maintainer's Mac, 2026-11-12).
    read_since = _read_since(db, seen, now)
    if not beat_ and works_on == "phone":
        key = "no_computer"
    elif asks or (w["queued"] and starter_stuck(db) == "waits"):
        # Nothing can start on the computer until the person approves in the chat that starts
        # it there (CC-6): said, with the work that waits and a link to that chat, never
        # "ready" and never "off". One that is only silent is made again by the route, never
        # the person's.
        key = "starter_waits"
    elif not beat_ and not has_bridge:
        key = "checking" if unsure else "off" if listed else "not_set_up"
    elif has_bridge is False and (age is None or age >= OFF_S):
        key = "gone" if age is not None and age >= GONE_S else "off" if listed else "no_bridge"
    elif age is not None and age >= GONE_S and not has_bridge:
        # Never "gone" on the check-in alone while the person's own list shows the computer
        # on: a Mac connected that day read as gone on a check-in from the day before (the
        # maintainer's copy, 2026-11-11).
        key = "checking" if unsure else "gone"
    elif age is not None and age >= OFF_S and not has_bridge:
        key = "off" if kept_off and not unsure else "checking"
    elif has_bridge and not pick_bridge(bridges(envs), db, now):
        # On, but in no folder known to hold the copy (local review 8): a chat started there
        # finds nothing, so none is started, and the person is asked to add the folder.
        key = "no_folder"
    elif w["queued"] and not listener_live(db, now) and starter_unanswering(db):
        # Work only the starter can start, and the starter has not woken for its last rings:
        # said plainly, never "Starting" or "Ready" (starter_unanswering). Never a card: the
        # route looks at it and makes it again, never the person (starter_seen).
        key = "starter_unanswered"
    elif beat_.get("linkedin") == "out" and read_since:
        # A chat there has moved a LinkedIn read on since that check-in: it is signed in, and the
        # check-in is older than that (read_since).
        key = "working" if w["started"] else "ready"
    elif beat_.get("linkedin") == "out" and _time(page_signin) and seen and \
            _time(page_signin) > seen:
        # Signed in since on the page (`page_signin`): "signed out" stayed on the computer's
        # row until the next chat ran there (the builder audit, 2026-11-10, CC-24). The page's
        # reader may be another browser, so softened, never cleared: unsure until a chat there
        # looks (the independent review, 2026-11-11).
        key = "signin_unsure"
    elif beat_.get("linkedin") == "out":
        key = "signed_out"
    elif stopped_today(beat_, now):
        # Only on the day LinkedIn stopped the reads: "paused" from a read that stopped once
        # stayed for good, the next day's reads and all.
        key = "paused"
    elif beat_.get("keep_cookies") == "off" and not read_since:
        key = "forgets"
    elif w["started"]:
        key = "working"
    else:
        key = "ready"
    if key in ("off", "checking", "not_set_up", "gone", "ready") and w["queued"] and \
            (listener_rung_lately(db, now) or
             (has_bridge is not False and starter_starting(db, now))):
        # The computer's own chat rung for this work, or the starter being made or rung for it,
        # and not back yet: it is starting there, said by the computer's own name, never "off"
        # meanwhile.
        key = "starting_chat"
    oldest = None
    asked = []
    for wid in w["queued"]:
        d = ((db.get("work") or {}).get(wid) or {}).get("data") or {}
        t = _time(d.get("asked_at"))
        oldest = t if oldest is None or (t and t < oldest) else oldest
        asked.append((str(d.get("asked_at") or ""), str(d.get("title") or "").strip()))
    waited = (now - oldest).total_seconds() if oldest else 0
    # Work a chat on the computer holds while only the person can move it (LinkedIn signed out
    # there, above all) is as stuck as work nobody started: the card says so too. Counted only
    # for queued work, a read held by a chat on the Mac that met a sign-out showed "running" with
    # nothing to tap, and the chat that answers the page sent the person to a chat (the
    # maintainer, 2026-11-11). Work waiting on its own sign-in card (waits_on_signin) has that.
    held, held_waited = held_there(db, now, w)
    for _, d in held:
        asked.append((str(d.get("asked_at") or ""), str(d.get("title") or "").strip()))
    # The words for a sign-in that did not last (cookies_seen): the same state, a truer line.
    # While keeping sign-ins is not known to be on and the person has never been asked, it is
    # asked first, once, before another sign-in: signed in again and again, it signed out
    # again, the setting "unknown" for good (the maintainer's Mac, 2026-11-11).
    lost = beat_.get("signin_lost") if isinstance(beat_.get("signin_lost"), dict) else None
    keep_ask = bool(lost) and beat_.get("linkedin") == "out" and \
        beat_.get("keep_cookies") != "on" and not keep_said
    if keep_ask and key == "signin_unsure":
        key = "signed_out"
    # Work waiting on its own Sign in to LinkedIn card: asked to keep the sign-in first, at
    # once, on a card of its own above it (the page holds the sign-in card back till then).
    on_signin = [d for d in ((doc or {}).get("data") or {} for doc in
                             (db.get("work") or {}).values()) if waits_on_signin(d)]
    # The chat on the computer that met the sign-out, while it is still there: the card names
    # it, where LinkedIn's sign-in is already open in its own browser.
    signin_chat = ""
    if key == "signed_out":
        for d in [d for _, d in held] + on_signin:
            sess = d.get("computer_session") if isinstance(d.get("computer_session"), dict) else {}
            if sess.get("id") and not sess.get("archived_at"):
                signin_chat = str(sess["id"])
                break
    # Signed in in a chat there, the card's steps keep the sign-in too (signin_steps): no
    # card of its own first, which asked for the same sign-in again in other words (issue 285).
    say = ("keep_signin" if key == "signed_out" and keep_ask and not signin_chat else
           "signed_out_lost" if key == "signed_out" and lost else
           "starter_" + asks if key == "starter_waits" and asks else key)
    if say == "keep_signin":
        asked += [(str(d.get("asked_at") or ""), str(d.get("title") or "").strip())
                  for d in on_signin]
    if key == "working" and all(not_come(db, wid, sid, now) for wid, sid in w["started"].items()):
        # A chat started there that has not come yet (local review 9): never "reading now".
        say = "starting"
    act = None if signin_chat else ACTION.get(say)
    action = None
    system = system_seen(db, envs, folders)
    if act:
        import claude_surfaces
        eid = claude_surfaces.for_system(act[0], system)
        action = {"label": act[1], "id": eid,
                  "steps": [ln for ln in claude_surfaces.steps(eid, page=True)
                            if ln[:1].isdigit()]}
    needs_them = key in ("off", "gone", "signed_out", "forgets", "no_bridge", "not_set_up",
                         "starter_waits", "starter_silent", "no_folder")
    rec = starter(db)
    names = chat_names() if names is None else names
    # The starter by the name it has in the person's list, never one it may not have yet.
    title = starter_title(rec, names)
    where = beat_.get("computer") or next((b["computer"] for b in bridges(kept)), "") \
        if kept is not None else beat_.get("computer") or ""
    line = SAY[say].format(where=_yours(where, start=False)) if say == "starting_chat" \
        else SAY[say].format(title=title) if say in ("starter_allow", "starter_mode") \
        else SAY[say]
    # Work only queued behind a chat at work there: its turn, never a computer or sign-in
    # problem (the maintainer's Mac, 2026-11-12). Said on the queued work's line alone.
    busy = busy_there(db, now, w) if w["queued"] else ""
    queued_line = (QUEUED_SAY.format(where=_yours(where, start=False))
                   if busy and busy != SIGNING_IN and not needs_them else "")
    return {"state": key, "line": line, "action": action, "say": say,
            # The starter's own ask: its card at once, work waiting or not (setup connects the
            # computer before any), since nothing moves until the person does it.
            "asks": asks,
            # The chat on the computer to sign in in (signed out there), by its own id, and by
            # the title the person's list of chats shows it under (chat_title).
            "signin_chat": signin_chat,
            "signin_title": chat_title(db, signin_chat) if signin_chat else "",
            # The line of work queued behind a chat at work there ("Waiting its turn on ...").
            "queued_line": queued_line,
            # A read already waiting on its own sign-in card is the one card for that sign-in:
            # every read queued or held behind it waits on the same one (issue 285: a second
            # card asked for it again).
            "card": needs_them and not (say in ("signed_out", "signed_out_lost") and on_signin)
                    and (bool(asks) or (bool(w["queued"]) and waited >= CARD_AFTER_S) or
                         (bool(held) and held_waited >= CARD_AFTER_S) or
                         (say == "keep_signin" and bool(w["queued"] or held or on_signin))),
            # The chat the person approves in, linked from the card (card): "open that chat"
            # named no chat and gave no way there (the local review, 2026-11-11, 7).
            "starter": ({"chat": str(rec.get("chat") or ""), "title": title}
                        if key == "starter_waits" and rec.get("chat") else None),
            # A starter replaced by a newer one: only the person can archive it (old_starter).
            "old_starter": old_starter(rec, names),
            # Every starter chat the person can archive now, the one replaced first, then the
            # one on record once the computer's own chat answers (starters_to_archive).
            "old_starters": starters_to_archive(db, now, names),
            "computer": beat_.get("computer") or "", "seen_at": beat_.get("seen_at"),
            # The computer's system, as it reported it (system_seen): "" where not known.
            "system": system,
            # Today's LinkedIn stop on the computer: the page's reading row and the reads the
            # cloud queues for the computer both follow it (app_model, app.computer_reads).
            "stopped": stopped_today(beat_, now),
            "waiting": len(set(w["queued"]) | set(w["started"]) | {wid for wid, _ in held}),
            # What waits, oldest first: the card names it (WAITING_SAY).
            "titles": [t for _, t in sorted(asked)],
            # The folder to add, where none Claude can start in holds the copy.
            "folder": copy_folder(db) if key == "no_folder" else "",
            "behind": older(beat_.get("version"), version)}


def _vkey(v) -> tuple | None:
    """A release number as numbers ("4.14.0" -> (4, 14, 0)), or None where it is not one."""
    parts = re.findall(r"\d+", str(v or ""))
    return tuple(int(x) for x in parts[:4]) if parts and re.match(r"^\s*v?\d", str(v)) else None


def older(theirs, ours) -> bool:
    """Is the computer's app (`theirs`) older than this copy's (`ours`)? Any difference was
    "behind", a newer computer too, and the brief promised an update that would not come (the
    builder audit, 2026-11-10, CC-23)."""
    a, b = _vkey(theirs), _vkey(ours)
    return bool(a and b and a < b)


def seen(db: dict, now: dt.datetime) -> dict | None:
    """The computer's state from the page's database, as the page is drawn with it (`app.py
    view`) and a tap on its card is checked against it (app_actions.Index), or None where it
    cannot be read: the page then shows what it showed before."""
    try:
        works_on = _works_on()
        st = state(db, now, version=app_version(), works_on=works_on,
                   page_signin=page_signed_in_at(), keep_said=keep_said())
    except Exception:  # noqa: BLE001  the page is drawn whatever the computer's record holds
        return None
    # Someone who never said they have a computer, with nothing waiting for one, keeps the
    # row as it was: nothing about a computer is pressed on a person without one. Nor on one
    # whose computer was set up and tested (`computer_ready`) and has not written to this page
    # yet: "Set it up once" was untrue for them.
    if st["state"] in ("not_set_up", "no_computer") and not st["waiting"] \
            and (works_on not in ("computer", "both") or _ready_said()):
        return None
    return st


def _ready_said() -> bool:
    """Was the computer side set up and tested here (`ready`, profile/place.json)?"""
    try:
        import place
        return bool(place.place_record().get("computer_ready"))
    except Exception:  # noqa: BLE001
        return False


def reads_there(rec: dict, st: dict, now: dt.datetime) -> bool:
    """Is the person's computer known ready to read LinkedIn, so work that reads it is sent
    there (`to: computer`, the page's peopleTo)? They work on a computer, and its setup was
    tested (`computer_ready` in profile/place.json, written by `ready`) or it wrote a heartbeat
    lately (`st`: `state`'s answer). Otherwise it is sent anywhere, where the page reads the
    profiles itself: sent to a computer with no bridge, no scheduled task and its setup put
    off, it waited for good, since no cloud chat may take it (the release review, 2026-11-09)."""
    if str(rec.get("works_on") or "") not in ("computer", "both"):
        return False
    if rec.get("computer_ready"):
        return True
    seen = _time((st or {}).get("seen_at"))
    return bool(seen and (now - seen).total_seconds() < OFF_S)


def networking_there(db: dict, now: dt.datetime) -> bool:
    """Does a networking run go to the person's computer, the whole run done there with its
    profile reads in Claude's browser (the page's peopleTo, for one asked in a chat too)? Their
    computer is known ready (reads_there, from profile/place.json and the page's heartbeat)
    and they have profiles read in the browser, not pasted or left alone."""
    try:
        import place
        sys.path.insert(0, os.path.join(_HERE, "network"))
        import reading
        if reading.reads_now() != "browser":
            return False
        return reads_there(place.place_record(), heartbeat(db), now)
    except Exception:  # noqa: BLE001  nothing to read: not known ready
        return False


def card(st: dict) -> dict | None:
    """The one To do card, in the shape of the page's other setup cards
    (tools/app_setup.py outside_item), or None when the person is not needed."""
    if not st.get("card"):
        return None
    import app_model
    said = WAITING_SAY.get(st.get("say") or st["state"]) or WAITING_SAY.get(st["state"])
    body = said.format(what=waiting_words(st.get("titles") or []),
                       folder=f"“{st['folder']}”" if st.get("folder") else "that holds it",
                       title=(st.get("starter") or {}).get("title") or STARTER_TITLE) \
        if said else st["line"]
    # Its one obvious next step on its face; Done only where there is something the person did
    # to confirm (signed in, switched it on). With the computer off, its own heartbeat says
    # when Claude is open again, so nothing is tapped (the screen review, 2026-11-09: the
    # card's face held only "Done").
    asks = st.get("say") in ("starter_allow", "starter_mode")
    item = {"id": "q-setup-computer", "kind": "setup",
            # The starter's own ask is one visit to one chat, said as that (the maintainer,
            # 2026-11-12): its button opens the chat, its steps name only what is still needed.
            # Its mode is a setting to change, never an OK to give (issue #275).
            "title": (MODE_CARD_TITLE if st.get("say") == "starter_mode" else
                      "Claude needs your OK once" if asks else "Your computer, for LinkedIn"),
            "body": body, "steps": (st.get("action") or {}).get("steps") or [],
            "options": [{"label": "Done", "action": "setup.done"}] if st.get("action") else [],
            "about": {"step": "computer", "say": st.get("say") or st["state"]},
            "rev": app_model.rev_of("computer", st["state"], body)}
    # No LinkedIn link on the computer's card: one opened beside the page is not where Claude
    # reads, and the person signed in there while the chat on their Mac still found the sign-in
    # page (the maintainer's Mac, 2026-11-12). The card's steps say where: Claude's browser in
    # the Claude app.
    if (st.get("starter") or {}).get("chat"):
        # The one way through is that chat's approval: the card opens it, by its own link
        # (code.claude.com/docs/en/cloud-environments, "Link output back to the session").
        item["open"] = {"label": "Open it", "url": CHAT_URL + st["starter"]["chat"]}
    if st.get("signin_chat"):
        # Signed out in the chat on the computer: the card names that chat, where the sign-in
        # page is open in its own browser, and gives the steps to open it in the Claude app
        # there. Never its link, which opens it without that browser (issue 286), and nothing
        # opens LinkedIn anywhere else.
        import claude_surfaces
        where = _yours(st.get("computer") or "", start=False)
        item.pop("open", None)
        item.update(title=SIGNIN_IN_CHAT_TITLE.format(where=where),
                    body=signin_in_chat(st.get("computer") or "", st.get("signin_title") or ""),
                    steps=signin_steps(st.get("system") or ""),
                    options=[{"label": SIGNED_IN_LABEL, "action": "setup.done"}])
        e = claude_surfaces.entry(claude_surfaces.for_system(SIGNIN_STEPS, st.get("system") or ""))
        item["link"] = claude_surfaces.official(e)
        item["checked"] = e.get("verified_on", "")
        item["rev"] = app_model.rev_of("computer", st["state"], item["body"], st["signin_chat"])
    if st.get("action"):
        import claude_surfaces
        e = claude_surfaces.entry(st["action"]["id"])
        item["link"] = claude_surfaces.official(e)
        item["checked"] = e.get("verified_on", "")
    return item


# ------------------------------------------------------------------ where it is done


def session_title(job: str, computer: str) -> str:
    job = " ".join(str(job or "work for your computer").split())[:50].rstrip()
    return SESSION_TITLE.format(job=job, computer=_plain_name(computer))


def find_copy_command(copy: str) -> str:
    """The one shell line that finds the person's copy in the folder a chat on the computer
    starts in, as deep as Documents/GitHub/<copy>, and by its own GitHub address, so the app's
    own copy, or a second one, beside it is never taken (local review 8). Runs the same in zsh
    and bash."""
    find = ("find . -maxdepth 6 -path '*/tools/app.py' -not -path '*/node_modules/*' "
            "-not -path '*/.claude/worktrees/*' -print 2>/dev/null")
    m = re.search(r"github\.com[:/]+([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", str(copy or ""))
    if not m:
        return find
    who = f"{m.group(1)}/{m.group(2)}".replace(".", "\\.")
    return (find + " | while IFS= read -r f; do d=\"${f%/tools/app.py}\"; if git -C \"$d\" "
            "remote get-url origin 2>/dev/null | grep -qiE '[:/]" + who + "(\\.git)?/?$'; then "
            "echo \"$d\"; fi; done")


def session_prompt(wid: str, title: str, url: str, copy: str) -> str:
    """The whole of what a chat started on the computer is told, complete from the start: it
    never needs another chat, and nothing it does waits on a message between chats."""
    return "\n".join([
        f"Do the work waiting for this computer on the person's job search page: \"{title}\" "
        f"(work item {wid}), then anything else waiting for this computer, without asking them "
        "anything in this chat. Never message another chat: the page and their copy carry "
        "everything back. Run every command below as written: they work in zsh and bash alike.",
        f"1. Find their copy (the copy of {copy}): the folder you are in, or the one below it "
        f"whose GitHub address is that copy's: {find_copy_command(copy)} and work in the first "
        "folder it prints. It prints nothing: their copy is not in this folder. Then tell their "
        "page, so it asks them to add the right folder: load ArtifactData (ToolSearch, "
        f"select:ArtifactData), then ArtifactData batch, url {url}, writes [{{\"op\": \"set\", "
        f"\"collection\": \"meta\", \"doc_id\": \"{LOST_PREFIX}<your id>\", \"data\": "
        "{\"folder\": \"<this folder's full path>\", \"chat\": \"<your id>\", \"at\": \"<the "
        "time now in UTC, as 2026-11-11T09:30:00Z>\", \"_v\": 1}}]; say in one line that their "
        "job search is not in this folder, and stop.",
        "2. python3 tools/app.py start --on \"<your model>\" --tools browser --work " + wid +
        ", and do what it prints.",
        "3. Load ArtifactData (ToolSearch, select:ArtifactData). Read the page's database into "
        f"a fresh folder in your scratchpad, $D: ArtifactData query, url {url}, once for each of "
        "the collections work, holds, beats and meta, each with out_dir $D and limit 1000. The "
        "page's screens are read only where a step brings the page up to date.",
        "4. python3 tools/app.py next \"$D\" --chat <your id> --kind computer --computer-only "
        "--on \"<your model>\" --claim-out \"$D/claim\", and send its claim batch. Refused, "
        "or nothing to take: another chat has it; go straight to step 7 and do steps 7 to 9, "
        "which let the chat that started you put this one away (stopped here, it stayed in "
        "the person's sidebar).",
        "5. Say how this computer is: look at Claude's browser (tabs_context, and whether a "
        "LinkedIn page shows the person signed in), then python3 tools/computer.py beat \"$D\" "
        "--chat <your id> --browser <shown|hidden> --linkedin "
        "<in|out|unknown>, and send the batch it prints (ArtifactData batch). LinkedIn signed "
        f"out (now, or at any profile later): open {LINKEDIN_LOGIN['url']} in Claude's browser, "
        "in a tab of its own, and show Claude's browser in this chat (its browser panel up), "
        "so the sign-in page is in front of them when they open this chat; put it on their page "
        "with python3 tools/app.py done \"$D\" --work <its id> --chat <your id> --kind computer "
        "--signin linkedin --question \"LinkedIn is signed out in Claude's browser.\" and send "
        "its batch (one card on their To do, which names this chat, where they sign "
        "in, in this chat's own browser: a sign-in beside their page did not reach it). The read "
        "now waits on that card, queued for their Done there or their sign-in here, either of "
        "which sends it on; it is never kept in this conversation instead, and nothing of the "
        "sign-in (its steps, a question, a wait) is written here. Meanwhile look for the "
        "sign-in yourself, saying nothing, each look: " + SIGNIN_LOOK.format(url=url,
                                                                               wid="<its id>") +
        ". Do what it prints: `look now` is the look itself, LinkedIn's feed opened afresh in "
        "Claude's browser and judged by signin-seen; `look` is the wait again; `signed-in`, "
        "`answered` and `stopped` say what next; `stop` is step 7 (a fresh chat carries on once "
        "they sign in). Judge only by what the feed shows when opened afresh, never by an "
        "address read before a wait, and never by the page. Never ask in this chat.",
        "Signed in (any look shows LinkedIn signed in, or the person says so here) while a job "
        "of yours waits on its sign-in: python3 tools/computer.py signed-in \"$D\" --work <its "
        "id> and send its batch (refused, or it says it is not waiting: the page sent the work "
        "back already, and there is nothing to send), write the heartbeat with --linkedin in, read the page's work again (step 3), "
        "then step 4 again and carry on from step 6. Never tell them to tap anything on the "
        "page for it.",
        "The person answers a question of the page's here, or asks this chat to do work the page "
        "holds for the computer (\"just read them here\"): python3 tools/app.py resume \"$D\" "
        "--work <its id> --chat <your id> --kind computer (with --answer \"<their words>\" for a "
        "question), send its batch, then carry on from step 6. Never read for it before that: the "
        "work is started again elsewhere and read twice.",
        "6. Follow the `steps` step 4 printed, in order. Reading LinkedIn: only the pages the "
        "work names, one at a time, as tools/network/pace.py PACE_RULE says; say what you do "
        "as you do it, and nothing about waiting you do not do. Where its steps did not measure "
        "it, before each finish: python3 tools/computer.py measure \"$D\" --work <its id> "
        "--chat <your id>, and send its batch.",
        "7. At the end, first make sure your save left this computer: python3 tools/land.py "
        "--wait-saved, as a Bash call with timeout 600000 (it waits for the save running in "
        "the background, and saves any change not saved yet), and do what it prints: `not "
        "sent yet` means the work is kept here until the next save sends it, and its cards say "
        "so (computer.py saved-here), never left silent. Never make a scheduled task: the "
        "cloud starts a chat here when work waits (COMPUTER.md, section 6, step 5). Then put "
        "away this computer's earlier chats of "
        "the app's (claude_surfaces: computer-chat-archive): list the desktop app's other chats "
        "here, asked in plain words, save what it shows as JSON ([{\"title\", \"status\", \"updated_at\"}]) to "
        "\"$D/chats.json\", run python3 tools/computer.py archivable \"$D/chats.json\" --dump "
        "\"$D\" --chat <your id>, and "
        "archive each chat it names. Where this chat cannot list them, skip it and say nothing "
        "about it. Then python3 tools/computer.py tidy-folders \"$D\": it removes the folders "
        "earlier chats here made whose work is on master, and says nothing to the person. "
        "Last, your final heartbeat, which tells the chat that started you this one may be put "
        "away: python3 tools/computer.py beat \"$D\" --chat <your id> "
        "--browser <shown|hidden> --linkedin <in|out|unknown> --read <ok|stopped|none>, and "
        "send its batch.",
        "8. Wake the chat that started you, so it puts this one away now, unless this chat stays "
        "open as your computer's own chat: python3 tools/computer.py ring \"$D\" --chat <your "
        "id> --file \"<your scratchpad>/bell.html\", and do what it prints where the Artifact "
        "tool is among yours (`stay` or `hand over`: its steps, instead of the rest of this "
        "step; nothing to do where it says so): the "
        "bell's read first, then its publish. Publishing is not among the tools this chat was "
        "given ahead: where it asks for an approval, or is still refused, skip it and say "
        "nothing; your finished work and last heartbeat already tell the page this chat waits "
        "to be put away, and the chat that started you puts it away at its next wake.",
        "9. Your last message says what was done in a few plain words, and nothing about saving, "
        "pull requests, merging or chats put away: the page shows how it went. Then stop: the "
        "chat that started you archives this one.",
        "After a compaction, or wherever you lose your place: python3 tools/computer.py prompt "
        f"--work {wid} prints these steps again with the id the work was claimed under; never "
        "claim it again under a new id.",
    ])


# The chats on the computer the app may put away: the ones it starts there (SESSION_TITLE), and,
# once the computer is set up, the setup chat, which the desktop app names from the line the
# person pasted into it ("Open my job search on this computer...", place.computer_paste). The
# one on a Mac on 2026-11-10 found none: the person had deleted the earlier chat by hand, and
# that one, the setup chat, did not carry the app's name either.
# The chats the app keeps for good are never among them, the starter included under its name
# since issue #289 (STARTER_TITLE): it holds the person's OK to use their computer, and one put
# away is made again, asking for that OK again.
APP_CHAT = re.compile(r"^\s*(?:Job search\s+\u00b7\s+\S.*\s+\u00b7\s+\S.*|Last Job Search\s+\u00b7\s+"
                      r"(?!(?:Your computer|Brief|Page|Scheduled runs|Computer link|Starts chats on "
                      r"your computer)\s*$)(?!Builder\b)\S.*)$", re.I)
_RUNNING = ("running", "working", "busy", "active", "progress", "streaming", "waiting",
            "requires", "blocked", "paused", "input", "permission")
# The states that say a chat has finished, as whole words ("incomplete" is not "complete").
# No state, or one not known here, keeps the chat: a list of titles alone, or one waiting on a
# permission prompt, was put away (audit HC-2; review of fix/helpers, item 7).
_FINISHED = ("idle", "complete", "completed", "done", "finished", "stopped", "ended")
# Used this lately (the listing's last-activity time), a chat is kept: one idle between the
# person's turns was put away.
ARCHIVE_QUIET_S = 3 * 3600


# In what `archivable` keeps: the setup chat, by its name, while it is the computer's own chat.
SETUP_KEPT = "<the setup chat>"


def _setup_title(title: str) -> bool:
    """Is this the setup chat's own title: the first sentence of the line pasted into it
    (place.computer_paste), exactly? A pattern matched a chat the person had named."""
    words = re.sub(r"[^a-z ]+", " ", title.lower()).split()
    return words == "open my job search on this computer".split()


def _chat_rows(listing) -> list[dict]:
    """The chats as the desktop app listed them, saved as JSON ([{title, id, status}], or
    titles alone) or as plain lines of titles."""
    if isinstance(listing, str):
        try:
            listing = json.loads(listing)
        except ValueError:
            listing = [ln.strip(" -*\t") for ln in listing.splitlines() if ln.strip()]
    if isinstance(listing, dict):
        listing = listing.get("sessions") or listing.get("chats") or []
    rows = []
    for x in listing or []:
        rows.append({"title": str(x)} if not isinstance(x, dict) else
                    {"title": str(x.get("title") or x.get("name") or ""),
                     "id": str(x.get("id") or x.get("session_id") or ""),
                     "status": str(x.get("status") or x.get("state") or ""),
                     "used": str(x.get("updated_at") or x.get("last_activity_at")
                                 or x.get("last_used") or "")})
    return rows


def keep_listener(db: dict, chat: str, now: dt.datetime) -> tuple[tuple, bool]:
    """(what `archivable` keeps, whether an earlier computer's own chat may go), for the chat
    `chat` on the computer listing the others. Kept by its id, its title and its name, the
    computer's own chat was never put away even after a newer one replaced it: the starter
    archived it from the cloud, which leaves a chat on the computer in the desktop app's list,
    so the person had two (issue #278). This chat being the computer's own chat, or about to
    be (the one there now does not answer, so this one stays at its end), any other of that
    name is the one replaced, and goes. With no `chat` (an older prompt), kept as before."""
    rec = listener(db)
    mine = (str(rec.get("chat") or ""), str(rec.get("title") or ""))
    if rec.get("setup") and not rec.get("named_ok"):
        # The setup chat became the computer's own chat (become-listener): under the name the
        # desktop app gave it until it says it renamed itself, and never put away as the setup
        # chat once the computer is set up.
        mine += (SETUP_KEPT,)
    if chat and is_listener(db, chat):
        return mine, True
    if chat and rec.get("chat") and listener_stale(db, now):
        return (), True
    return mine + (LISTENER_TITLE,), False


def archivable(listing, set_up: bool, now: dt.datetime | None = None, keep=(),
               old_listener: bool = False) -> list[dict]:
    """The chats to archive on this computer, of those the desktop app listed (this chat is
    never among them): every finished one the app started there, and the setup chat once the
    computer is set up (`set_up`, profile/place.json computer_ready). Only one whose listed state
    says it has finished: one still running or waiting, one with no state or a state not known
    here, and any other the person keeps, is left. `keep`: the computer's own chat, by its id
    and its titles (listener), never put away. `old_listener`: one named as the computer's own
    chat is an earlier one, replaced (keep_listener), and goes too."""
    import app_model
    import tidy
    now = now or dt.datetime.now(dt.timezone.utc)
    keep = {str(k).strip() for k in keep or () if k}
    out = []
    for r in _chat_rows(listing):
        t = r["title"].strip()
        if t in keep or (r.get("id") and r["id"] in keep):
            continue
        if SETUP_KEPT in keep and _setup_title(t):
            continue
        words = set(re.findall(r"[a-z]+", r.get("status", "").lower().replace("_", " ")))
        if not t or words & set(_RUNNING) or not words & set(_FINISHED):
            continue
        used = app_model.parse_time(r.get("used"))
        if used is not None and (now - used).total_seconds() < ARCHIVE_QUIET_S:
            continue
        # The computer's own chat by either of its names: "Job search: on your computer" before
        # the chats were named Last Job Search (#289), so an older one replaced still goes.
        if APP_CHAT.match(t) or (set_up and _setup_title(t)) or \
                (old_listener and (t == LISTENER_TITLE or tidy.LISTENER_NAME.match(t))):
            out.append(r)
    return out


def ready(name: str, today: dt.date) -> str:
    """Write, dated, that the computer side is set up and its test read worked, in
    profile/place.json (`computer_ready`, `computer_name`): the trace the computer-linkedin
    upgrade looks for. Only into a profile that exists."""
    import person
    import place
    if not person.exists("person.json"):
        return "ready: no profile here, nothing written"
    got = dict(place.place_record(), computer_ready=today.isoformat(),
               computer_name=_plain_name(name), computer_copy=copy_place())
    path = person.path(place.PLACE_FILE)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(got, fh, indent=2)
        fh.write("\n")
    return f"ready: {_plain_name(name)} set up and tested on {today.isoformat()}"


def task_spec(root: str) -> dict:
    """The scheduled task as a chat on the computer makes it (claude_surfaces: routines-local):
    Local, in the copy's folder, hourly, in Auto, with a prompt that stops at once when nothing
    waits."""
    return {"name": TASK_NAME, "where": "Local (only on this computer)", "folder": root,
            "schedule": f"every {TASK_EVERY_MIN} minutes" if TASK_EVERY_MIN < 60 else "hourly",
            "permission_mode": "Auto", "prompt": TASK_PROMPT}


def task_steps(url: str) -> list[str]:
    """What a run of the scheduled task does: one read of the page's work, and nothing more
    when nothing waits for this computer."""
    return [
        "1. Load ArtifactData (ToolSearch, select:ArtifactData). ArtifactData query, url "
        f"{url}, out_dir a fresh folder in your scratchpad, $D, limit 1000, once for each of "
        "the collections work and meta.",
        "2. python3 tools/computer.py waiting \"$D\". It prints nothing: python3 "
        "tools/computer.py keep-alive \"$D\" --file \"<your scratchpad>/bell.html\" and do what "
        "it prints (it keeps the computer's own chat listening); it prints nothing: stop now "
        "and say nothing.",
        "3. Otherwise, for the first id under \"queued\", follow from step 2 the steps that "
        "python3 tools/computer.py prompt --work <that id> prints, in this chat.",
    ]


def keep_alive(db: dict, now: dt.datetime, path: str) -> str:
    """What a run of the scheduled task with nothing queued does for the computer's own chat:
    nothing, now. It rang a listener quiet for LISTENER_QUIET_S so its watch would not lapse,
    and each ring woke that chat's whole history with nothing to do; its wait finds its rings
    on GitHub whether its watch holds or not (listener_wait, issue #322). Kept for a task made
    before, whose steps still run it."""
    return ""


def route(db: dict, now: dt.datetime, chat: str = "", envs=None, folders=None,
          tools=(), url: str = "", copy: str = "", works_on: str = "", kind: str = "") -> dict:
    """Where the work waiting for the computer is done now, the first that works of the
    chain in this module's notes: {route, line, call?, steps?, first?}. `envs`:
    list_environments' answer; `folders`: list_computer_folders'; `tools`: the tool names
    this chat has (create_session, request_computer_folder, the computer's browser); `kind`,
    where this chat is (else app_listen.chat_kind()), as a wake that was told it says."""
    import app_listen
    kind = kind or app_listen.chat_kind()
    w = waiting(db, now)
    tools = {t for x in ([tools] if isinstance(tools, str) else tools or ())
             for t in _TOOL_SPLIT.split(str(x or "")) if t}
    had = tools_had(tools)
    # The starter is never handed a step back: no chat started it, so a hand-back reached
    # nobody, and it read "This chat has no tool for part of this: make none of it here" as
    # its whole answer (issue #279). It was made with Claude's cloud tools and publishes its
    # own bell, so it has every tool a step names; whether it can start a chat at all is still
    # decided by what it listed (can_start).
    back = had | set(TOOL_WORDS) if is_starter(db, chat) else had
    # With no list given, the one kept on the page while it is fresh (local review 2).
    if envs is None:
        envs = known_envs(db, now)
    st = state(db, now, envs=envs, works_on=works_on)
    if not w["queued"]:
        # A chat on the computer whose work is over (or waits on the person) is put away by the
        # starter, the one chat whose approval reaches the computer: woken for it here, but
        # only where the computer has no own chat that answers. That chat puts the app's
        # finished chats there away itself (listener_woke, and every job's step 7), and the
        # starter is never rung while it lives: two chats kept for one computer was one too
        # many (the maintainer, 2026-12-10).
        if w["finished"] and chat and starter(db).get("bell") and not is_starter(db, chat) \
                and kind == "cloud" and not listener_live(db, now) \
                and not starter_put_away(db):
            return _hand_back(_starter_route(db, now, w["finished"][0]["work"], w, url, copy,
                                             ""), back, chat)
        return {"route": "none", "line": "", "waiting": w}
    wid = w["queued"][0]
    item = (db["work"][wid] or {}).get("data") or {}
    chats = db.get("chats") or {}
    live = [d for d in ((doc or {}).get("data") or {} for doc in chats.values())
            if d.get("kind") == "computer" and d.get("watching") is not False
            and _time(d.get("seen_at")) and (now - _time(d["seen_at"])).total_seconds() < FRESH_S]
    # This chat is on the computer, with Claude's browser: it takes the work itself. A chat the
    # person opened there, with no list of computers to ask and no heartbeat yet, was routed
    # to "paste", and its page said the computer was off while it sat open on it.
    import place
    cloud = kind == "cloud"
    browser = place.browser_of(tools, cloud)
    here = not cloud and browser == "pane"
    if live or here:
        out = {"route": "computer chat", "work": wid,
               "line": "Your computer's chat takes it.", "waiting": w}
        if here:
            out["then"] = ("this chat is on the computer and has Claude's browser: take it here, "
                           "python3 tools/app.py next <dump> --chat <your id> --kind computer "
                           "--on \"<your model>\" --claim-out <dump>/claim, send its claim "
                           "batch, and follow the steps it prints.")
        return out
    # One chat at a time on the computer: they share one browser pane. While one the app
    # started there is at work (claimed and moving, or just started), the next piece of work
    # waits for it, and it takes it next (`next --computer-only`). Two jobs started two chats
    # moving one browser, and a read could be saved under the wrong person (the builder audit,
    # 2026-11-10, CC-8).
    busy = busy_there(db, now, w)
    if busy:
        return {"route": "computer busy", "work": wid,
                "line": ("It starts once you are signed in to LinkedIn." if busy == SIGNING_IN
                         else "Your computer's chat takes it next."), "waiting": w}
    # The computer's own chat, kept open after an earlier job and watching its bell: rung, it
    # takes the work with no new chat and nobody's OK. Every chat started from the cloud asked
    # the person to Allow it, each time (issue #250). One that does not answer is stale, and the
    # chain below goes on as before (the CLI marks it).
    lis = listener(db)
    if lis.get("chat") and lis.get("bell") and lis["chat"] != chat and listener_live(db, now):
        if listener_rung_lately(db, now):
            return {"route": "computer chat rung", "work": wid, "line": LISTENER_TAKES,
                    "waiting": w}
        bell = lis["bell"]
        return _hand_back({
            "route": "ring computer chat", "work": wid, "line": LISTENER_TAKES, "bell": bell,
            "then": ("python3 tools/computer.py bell-file <your scratchpad>/bell.html --for "
                     "listener, then " + ring_steps(bell, "<your scratchpad>/bell.html",
                                                    "listener-rung")),
            "_calls": [("Artifact", {"action": "read", "url": bell}),
                       ("Artifact", {"action": "publish", "file_path": "<dump>/bell.html",
                                     "url": bell}),
                       ("ArtifactComments", {"action": "watch", "url": bell, "on": False})],
            "_after": ("python3 tools/computer.py listener-rung <dump>, and send its batch "
                       "(ArtifactData batch)" + RING_LANDS + ". Say nothing about it to the "
                       "person."),
            "waiting": w}, back, chat)
    listed_on = bridges(envs)
    found = pick_bridge(listed_on, db, now, copy)
    if listed_on and not found:
        # On, but in no folder known to hold the copy: a chat started there finds nothing, so
        # none is started; the page asks the person to add the folder (local review 8).
        return {"route": "no folder", "work": wid, "line": SAY["no_folder"], "waiting": w}
    can_start = "create_session" in had
    # A chat that cannot start one itself (a page helper's own agent has no create_session)
    # still rings the starter, and hands back what it has no tool for (making the starter,
    # looking at it): it said the computer was off and that nothing in the cloud could start
    # it, while the person's list showed the Mac on (2026-11-11, local review 3).
    helper = bool(found) and bool(chat) and not is_starter(db, chat) \
        and kind == "cloud"
    beat_ = heartbeat(db)
    seen = _time(beat_.get("seen_at"))
    task_takes = bool(beat_.get("task") and seen and (now - seen).total_seconds() < OFF_S)
    if helper:
        # Any cloud chat but the starter wakes the starter (or makes it once): the approval a
        # chat on the computer needs ties the approving chat to the person's devices for good,
        # and a helper that held it could not archive itself (the maintainer, 2026-11-10).
        got = _starter_route(db, now, wid, w, url, copy, runs_there(found[0]["computer"]))
        if got["route"] == "make starter" and task_takes:
            # Made only on demand: where a scheduled task on the computer takes the work
            # anyway, no chat is made to hold the person's OK (the maintainer, 2026-12-10).
            got = {"route": "none"}
        if got["route"] == "make starter" and not can_start:
            # On, and only a chat with create_session can start the starter: handed back to it
            # (local review 3), and said to the person without a word about chats, which chat
            # starts it being Claude's business (the maintainer, 2026-11-11).
            got = dict(got, route="on, start it elsewhere", computer=found[0]["computer"],
                       line=f"{_yours(found[0]['computer'])} is on, and Claude starts reading "
                            "there next.")
        # "none": no copy to start it from; the rest of the chain still works, a folder or
        # the browser the computer lends this chat.
        if got["route"] != "none":
            return _hand_back(got, back, chat)
    if found and can_start and not helper:
        b = found[0]
        title = session_title(item.get("title") or item.get("kind"), b["computer"])
        call = {"environment_id": b["id"], "title": title,
                "prompt": session_prompt(wid, item.get("title") or item.get("kind") or "", url,
                                         copy or "their job search"),
                # The page's data tools, pre-approved as a cloud job's chat gets them (app.py
                # CHILD_TOOLS): without them each read and write of the page asked the person,
                # in a chat on their computer they never open, and its last steps (the
                # heartbeat, waking the starter that puts it away) never ran, so it was left
                # open (the second audit, 2026-11-10, C6).
                "extra_allowed_tools": list(STARTER_TOOLS),
                "permission_mode": app_listen.SESSION_MODE}
        return _hand_back({"route": "computer session", "work": wid, "computer": b["computer"],
                "line": runs_there(b["computer"]), "tool": "create_session", "call": call,
                "then": (f"create_session with this call.{COMPUTER_MODE_REFUSED} Refused as "
                         "elevated_session_untrusted_device: list_triggers, then python3 "
                         "tools/computer.py trust-check --chat <your id> --triggers - with its "
                         "answer on standard input, and do what it prints: approving ties this chat to the person's "
                         "own devices for good, and a scheduled task bound to it then fails, so "
                         "each is moved to a chat of its own with the copy attached first. Then "
                         "python3 tools/computer.py starter-waits <dump> --on allow and send its "
                         "batch (their page asks them to answer the question in this chat), "
                         "then confirm_repository_trust with the content_digest the refusal gave "
                         "(one card for the person, once, and only ever in this chat, the one "
                         "that starts chats on their computer), python3 tools/computer.py trusted "
                         "--chat <your id>, python3 tools/computer.py starter-waits <dump> --on "
                         "none and send its batch, and the same create_session again, exactly as "
                         "printed (refused then because of its permission_mode: as above). "
                         "Started: "
                         f"python3 tools/computer.py started <dump> --work {wid} --session <its "
                         f"id> --env {b['id']} --computer \"{b['computer']}\", and send its "
                         "batch. Never message it, and set no reminder or check-in for "
                         "it (each is one more prompt for the person): it reports through the "
                         "page."),
                "waiting": w}, back, chat)
    if task_takes:
        return {"route": "computer task", "work": wid,
                "line": "Your computer takes it within the hour, while Claude is open there.",
                "waiting": w}
    usable = [f for f in ((folders or {}).get("folders") or []) if f.get("online", True)] \
        if isinstance(folders, dict) else []
    if usable and "request_computer_folder" in had:
        f = usable[0]
        return {"route": "computer folder", "work": wid,
                "line": f"Using your {_plain_name(f.get('computer_name'))}.",
                "tool": "request_computer_folder", "call": {k: f.get(k) for k in ("environment_id", "computer_name", "folder")},
                "then": ("request_computer_folder with this call; attached: claim it here with "
                         "python3 tools/app.py next <dump> --chat <id> --kind computer "
                         "--computer-only --lent and do it here, with --kind computer on every "
                         "app.py done."), "waiting": w}
    if browser == "linked":
        return {"route": "linked browser", "work": wid,
                "line": "Reading it with your computer's browser.",
                "then": ("this chat has the computer's browser: claim it with python3 "
                         "tools/app.py next <dump> --chat <id> --kind computer --computer-only "
                         "--lent and do it here, with --kind computer on every app.py done."),
                "waiting": w}
    # Never "the computer is off" on an old check-in alone: with no list of the person's
    # computers given, the chat asks for it first. Judged by the Mac's last check-in, a Mac
    # that was on and listed read as off, and the work waited (a person's copy, 2026-11-10).
    # A chat with no list of its own (a subagent of the page's chat) hands the asking back to
    # the chat that started it, and the page's row says Claude is checking meanwhile.
    if envs is None and (kind == "cloud"
                         or had & {"create_session", "list_environments"}):
        return _hand_back({
            "route": "ask", "work": wid, "line": "", "tool": "list_environments", "call": {},
            "then": ("list_environments first, save its answer to a file, then run "
                     "python3 tools/computer.py route again with --envs <that file>: "
                     "whether the computer is on is what that list says, never its last "
                     "check-in alone."),
            "_after": ("save its answer to <dump>/envs.json, then "
                       + ROUTE_AGAIN.replace("--tools", "--envs <dump>/envs.json --tools")
                       + ". Say nothing about it to the person."),
            "waiting": w}, back, chat)
    if found:
        name = found[0]["computer"]
        yours = _yours(name)
        if is_starter(db, chat) or can_start:
            # The starter with no way to start it here, or a chat with create_session but no
            # address of the copy to make the starter from: said plainly, never handed on (the
            # starter's rules forbid it) and never "this chat has no create_session" to a chat
            # that has it (the review of 4.15.1, finding 5).
            return {"route": "on, next brief", "work": wid, "computer": name,
                    "line": f"{yours} is on: Claude starts there with your next brief.",
                    "waiting": w}
        # On, by the person's own list, and no starter can be made from here: handed to the
        # chat that started this one, which routes with its own tools; never "off".
        return _hand_back({
            "route": "on, start it elsewhere", "work": wid, "computer": name,
            "line": f"{yours} is on, and Claude starts reading there next.",
            "then": ("this chat has no create_session to start Claude on the computer with. "
                     "Never tell the person the computer is off."),
            "_calls": [],
            "_after": (ROUTE_AGAIN + " (a chat with create_session). Say nothing about it to "
                       "the person."),
            "waiting": w}, back, chat)
    out = {"route": "paste", "work": wid, "line": st["line"], "action": st["action"],
           "paste": True, "waiting": w}
    if st["state"] == "ready" and envs is not None:
        # Seen lately, but the person's own list does not show it on for Claude: never "off"
        # on a check-in that is fresh (local review 3).
        out["line"] = SAY["no_bridge"]
    return out


_DUMP_RX = re.compile(r"<dump>([^\s,;\"']*)")


def filled(got: dict, dump: str, now: dt.datetime) -> dict:
    """A route as the command prints it: the bell page written where it rings the starter, and
    the folder named in its steps and hand-back, which the chat that makes a hand-back's calls
    does not know (it started the one that read the page)."""
    got = dict(got)
    if got.get("route") in ("ring starter", "ring computer chat") and got.get("bell"):
        mine = got["route"] == "ring computer chat"
        path = write_bell(os.path.join(dump, "bell.html"), now,
                          "listener" if mine else "starter")
        if not got.get("handback"):
            got["then"] = ring_steps(got["bell"], path, "listener-rung" if mine else "rung")

    def text(x: str) -> str:
        return _DUMP_RX.sub(lambda m: '"' + os.path.abspath(dump) + m.group(1) + '"', x)

    def value(v):
        if isinstance(v, str):
            return v.replace("<dump>", os.path.abspath(dump))
        if isinstance(v, dict):
            return {k: value(x) for k, x in v.items()}
        if isinstance(v, list):
            return [value(x) for x in v]
        return v
    if got.get("then"):
        got["then"] = text(got["then"])
    lines = []
    for ln in got.get("handback") or []:
        if ln.startswith("call: "):
            tool, _, args = ln[len("call: "):].partition(" ")
            ln = f"call: {tool} {json.dumps(value(json.loads(args)), ensure_ascii=False)}"
        else:
            ln = text(ln)
        lines.append(ln)
    if lines:
        got["handback"] = lines
    return got


def started(db: dict, wid: str, session: str, env: str, computer: str, now: dt.datetime,
            out_dir: str, dump_dir: str = "") -> list[str]:
    """The batch that notes the chat started on the computer for `wid`, so no second one is
    started for it, its card says where it is done, and it is archived once over."""
    import page_db
    doc = (db.get("work") or {}).get(page_db.safe_id(wid))
    if doc is None:
        raise KeyError(f"no work {wid!r} in the dump; read work again")
    d = doc["data"]
    say = runs_there(computer)
    steps = list(d.get("steps") or [])[-5:] + [{"at": _stamp(now), "text": say}]
    # The chat started before this one is kept, to be put away: written over, its id was lost
    # and the chat stayed in the person's sidebar (local review 9).
    # Put away ones are kept too, so the record says every chat started for it was.
    earlier = [dict(x) for x in d.get("computer_earlier") or [] if isinstance(x, dict) and x.get("id")]
    prev = d.get("computer_session") if isinstance(d.get("computer_session"), dict) else {}
    if prev.get("id") and prev["id"] != session and all(e["id"] != prev["id"] for e in earlier):
        earlier.append({k: prev[k] for k in ("id", "env", "computer", "at", "archive_refused",
                                             "archived_at") if prev.get(k)})
    # `say`: the work card keeps the line while the work runs, past the steps after it.
    fields = {"computer_session": {"id": session, "env": env, "computer": _plain_name(computer),
                                   "at": _stamp(now), "say": say}, "steps": steps,
              "computer_earlier": earlier[-EARLIER_KEEP:]}
    w = page_db.Writes(out_dir)
    w.add("update", "work", wid, fields, if_version=doc["version"])
    if dump_dir:
        page_db._keep_dump(dump_dir, "work", wid, dict(d, **fields), int(doc["version"] or 1) + 1)
    return w.save("computer-started")


SAVED_HERE_SAID = ("Saved on your computer, not yet in your copy: it goes in with the next "
                   "save there.")


def saved_here(db: dict, chat: str, now: dt.datetime, out_dir: str) -> list[str]:
    """The batch that says, on the card of each piece of work this chat on the computer
    finished, that its save is kept on the computer and not yet in the copy (land.py
    --wait-saved said not sent yet): still done, with `saved_here` and one line on its card.
    Never failed: Try again read the same LinkedIn profiles again while the work sat on the
    Mac, and the next save there sends it (land._push_left_behind; the independent review,
    2026-11-11). Silent, the page showed it done with nothing said (CC-1)."""
    import page_db
    w = page_db.Writes(out_dir)
    at = _stamp(now)
    for wid, doc in (db.get("work") or {}).items():
        d = (doc or {}).get("data") or {}
        if not chat or str(d.get("claimed_by") or "") != chat or \
                str(d.get("status") or "") != "done" or d.get("saved_here"):
            continue
        steps = list(d.get("steps") or [])[-5:] + [{"at": at, "text": SAVED_HERE_SAID}]
        w.add("update", "work", wid, {"saved_here": {"at": at}, "steps": steps},
              if_version=doc.get("version"))
    return w.save("computer-saved-here") if w.entries else []


def _git(root: str, *args: str):
    import subprocess
    # --no-optional-locks: a look never writes git's index, whose time says when a chat last
    # worked in a folder (_last_used); git status refreshes it otherwise.
    return subprocess.run(["git", "--no-optional-locks", "-C", root, *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def _worktrees(root: str) -> list[dict]:
    """git worktree list, as [{path, branch, head}], the main folder first."""
    out, cur = [], {}
    for ln in (_git(root, "worktree", "list", "--porcelain").stdout or "").splitlines() + [""]:
        if not ln.strip():
            if cur.get("path"):
                out.append(cur)
            cur = {}
        elif ln.startswith("worktree "):
            cur["path"] = ln[len("worktree "):].strip()
        elif ln.startswith("HEAD "):
            cur["head"] = ln[len("HEAD "):].strip()
        elif ln.startswith("branch "):
            cur["branch"] = ln[len("branch "):].strip().replace("refs/heads/", "", 1)
    return out


def _build_noise(rel: str) -> bool:
    """An ignored file that is only build noise (save_state.NOISE: caches, LaTeX's leftovers),
    never one of the person's never-committed files (save_state.NEVER: the LinkedIn download,
    the salary data, the mail cursor), which git worktree remove would delete with the folder."""
    import fnmatch
    import save_state
    rel = rel.replace("\\", "/").rstrip("/")
    parts = rel.split("/")
    if any(p in ("__pycache__", ".pytest_cache") for p in parts):
        return True
    if any(fnmatch.fnmatch(rel, k) or fnmatch.fnmatch(parts[-1], k) for k in save_state.NEVER):
        return False
    return any(fnmatch.fnmatch(rel, pat) for pat in save_state.NOISE)


def _ignored(path: str) -> list[str]:
    """The ignored files and folders in a checkout, as git lists them."""
    st = _git(path, "status", "--porcelain", "--ignored=matching", "--untracked-files=all")
    out = []
    for ln in (st.stdout or "").splitlines():
        if ln.startswith("!! "):
            p = ln[3:].strip()
            if p.startswith('"') and p.endswith('"'):
                p = p[1:-1]
            out.append(p)
    return out


def _last_used(path: str) -> float:
    """When a chat last worked in this folder: its git folder's index, HEAD and HEAD log."""
    gd = (_git(path, "rev-parse", "--absolute-git-dir").stdout or "").strip()
    times = []
    for name in ("index", "HEAD", os.path.join("logs", "HEAD")):
        try:
            times.append(os.path.getmtime(os.path.join(gd, name)))
        except OSError:
            pass
    return max(times) if times else float("inf")


def _chats_of(path: str) -> dict:
    """The chats this folder says it was started for (app_setup's ljs-job-chats.json in its
    own git folder), and the claims made from it (ljs-claims.json)."""
    gd = (_git(path, "rev-parse", "--absolute-git-dir").stdout or "").strip()
    got = {}
    for name in ("ljs-job-chats.json", "ljs-claims.json"):
        try:
            with open(os.path.join(gd, name), encoding="utf-8") as fh:
                rec = json.load(fh) or {}
        except (OSError, ValueError, TypeError):
            continue
        if isinstance(rec, dict):
            got[name] = rec
    return got


def _put_away(db: dict | None, chats: dict) -> bool:
    """Is every chat this folder names known to be put away (its computer_session archived on
    the page), and every work it claimed ended? Unknown is never put away."""
    if not chats:
        return True
    if db is None:
        return False
    import page_db
    work = db.get("work") or {}
    sessions = {}
    for doc in work.values():
        sess = ((doc or {}).get("data") or {}).get("computer_session")
        if isinstance(sess, dict) and sess.get("id"):
            sessions[str(sess["id"])] = sess
    for key in (chats.get("ljs-job-chats.json") or {}):
        sess = sessions.get(str(key).replace("local-", "", 1)) or sessions.get(str(key))
        if not sess or not sess.get("archived_at") or sess.get("archive_refused"):
            return False
    for wid in (chats.get("ljs-claims.json") or {}):
        d = (work.get(page_db.safe_id(wid)) or {}).get("data")
        if d is None or str(d.get("status") or "") not in page_db.FINISHED:
            return False
    return True


def stale_worktrees(root: str, db: dict | None = None,
                    now: dt.datetime | None = None) -> list[dict]:
    """The folders of its own the app's chats made on this computer that are safe to remove.
    Each computer chat made one and none were removed (the builder audit, 2026-11-10, CC-17);
    the first try at removing them also took a folder a chat had just made, one holding a
    resume never committed, and the person's own folder (the independent review, 2026-11-11).
    Only a folder sync_app.worktree made (under <main>/.claude/worktrees, on a chat/ branch),
    never the main folder or this chat's own, whose branch is merged into origin/master, with
    nothing uncommitted or untracked, no ignored file but build noise, no save running, not
    used for MAIN_CHAT_HOURS, and every chat it names known to be put away (`db`)."""
    import land
    import sync_app
    trees = _worktrees(root)
    if not trees:
        return []
    main = os.path.realpath(trees[0].get("path") or "")
    allowed = os.path.join(main, sync_app.WORKTREES)
    here = {main, os.path.realpath(root), os.path.realpath(os.getcwd())}
    quiet = sync_app.MAIN_CHAT_HOURS * 3600
    out = []
    import time
    for t in trees[1:]:
        path, name = t.get("path") or "", t.get("branch") or ""
        real = os.path.realpath(path) if path else ""
        if not real or not name.startswith("chat/") or not os.path.isdir(real) or real in here:
            continue
        if os.path.dirname(real) != os.path.realpath(allowed):
            continue
        if time.time() - _last_used(real) < quiet:
            continue
        if _git(root, "merge-base", "--is-ancestor", t.get("head") or name,
                "origin/master").returncode != 0:
            continue
        if (_git(real, "status", "--porcelain", "--untracked-files=all").stdout or "").strip():
            continue
        if any(not _build_noise(p) for p in _ignored(real)):
            continue
        if land.landing(real) or land.wanted(real):
            continue
        if not _put_away(db, _chats_of(real)):
            continue
        # In the computer's own form: git says D:/a/b on Windows, and the folder was then
        # named one way to the person and compared another (the suite on Windows, 2026-11-11).
        out.append({"path": os.path.normpath(path), "branch": name})
    return out


def remove_worktrees(root: str, trees: list[dict]) -> list[str]:
    """Each folder removed the safe way (git refuses one with changes) and its merged branch
    deleted the safe way (git refuses one not merged); what was removed."""
    done = []
    for t in trees:
        if _git(root, "worktree", "remove", t["path"]).returncode == 0:
            _git(root, "branch", "-d", t["branch"])
            done.append(t["path"])
    return done


SIGNED_IN_SAID = "Signed in to LinkedIn"


class NotWaiting(KeyError):
    """The work is there but not waiting on a sign-in: already handled, nothing to send. Said
    as an error (exit 2, the id quoted), a chat read "already handled" as a failure (the builder
    audit, 2026-11-10, CC-26)."""


def waits_on_signin(item: dict) -> bool:
    """Is this work stopped on a LinkedIn sign-in only (app.py done --signin linkedin, or a
    question from before that said it was signed out)?"""
    if str(item.get("status") or "") != "needs_you":
        return False
    needs = item.get("needs") if isinstance(item.get("needs"), dict) else {}
    if needs.get("signin") == "linkedin":
        return True
    return str(item.get("to") or "") == "computer" and \
        "signed out" in str(item.get("note") or "").lower()


def signed_in(db: dict, wid: str, now: dt.datetime, out_dir: str, dump_dir: str = "") -> list[str]:
    """The batch that answers a job's own sign-in question once a chat on the computer has seen
    LinkedIn signed in, and puts the job back in the queue for that chat to carry on with. A
    chat that saw the sign-in work still told the person to tap Done on the page, and the job
    stayed parked (the maintainer, 2026-11-10). Its chat there is kept as at work, so no second
    one is started for it meanwhile."""
    import page_db
    doc = (db.get("work") or {}).get(page_db.safe_id(wid))
    if doc is None:
        raise KeyError(f"no work {wid!r} in the dump; read work again")
    d = doc["data"]
    if not waits_on_signin(d):
        raise NotWaiting("it is not waiting on a sign-in now (the page sent it back already, "
                         "or it never was): nothing to send; carry on as it is")
    # The page's own answer, as its Signed in tap writes it (page_db.answered).
    fields = page_db.answered(d, SIGNED_IN_SAID, _stamp(now))
    sess = d.get("computer_session") if isinstance(d.get("computer_session"), dict) else {}
    if sess.get("id"):
        fields["computer_session"] = dict(sess, at=_stamp(now))
    w = page_db.Writes(out_dir)
    w.add("update", "work", wid, fields, if_version=doc["version"])
    if dump_dir:
        page_db._keep_dump(dump_dir, "work", wid, dict(d, **fields), int(doc["version"] or 1) + 1)
    return w.save("computer-signed-in")


_SIGNIN_TITLE = re.compile(r"\b(?:sign in|log in|login|security verification|sign up|join "
                           r"linkedin)\b", re.I)


def signin_seen(url: str, title: str = "") -> str:
    """"signed-in", "verifying" or "waiting", from what LinkedIn's feed showed just now in
    Claude's browser (SIGNIN_SEEN): a sign-in, check or join page is not signed in, and any
    other LinkedIn page is, wherever the feed sent it (a list of known pages missed some)."""
    sys.path.insert(0, os.path.join(_HERE, "network"))
    import reading
    url = str(url or "").strip()
    kind = reading.url_kind(url)
    if kind != "signed-in" and kind != "waiting":
        return kind
    if not re.search(r"(?:^|[/.])linkedin\.com(?:[/:?#]|$)", url, re.I):
        return "waiting"
    if re.search(r"linkedin\.com/(?:login|uas/|authwall|signup|checkpoint|m/login|"
                 r"start/join|reg/)", url, re.I) or _SIGNIN_TITLE.search(str(title or "")):
        return "verifying" if re.search(r"checkpoint/challenge", url, re.I) else "waiting"
    return "signed-in"


def signin_wait(item: dict, now: dt.datetime) -> tuple[str, int]:
    """("look" | "stop" | "answered", seconds left): whether a chat on the computer that found
    LinkedIn signed out goes on looking for the sign-in (SIGNIN_WAIT_S from its question)."""
    if not waits_on_signin(item):
        return "answered", 0
    asked = _time(item.get("asked_you_at")) or now
    left = int(SIGNIN_WAIT_S - (now - asked).total_seconds())
    return ("look", left) if left > 0 else ("stop", 0)


def archived(db: dict, wid: str, now: dt.datetime, out_dir: str,
             refused: bool = False, session: str = "", dump_dir: str = "") -> list[str]:
    """The batch that notes its computer chat was archived (archive_session), or, `refused`,
    that archive_session refused because the chat is still at work: then it is not put away,
    so no second chat starts beside it (busy_there), and it is asked again later. Recorded as
    put away, a chat still running let a second one start on the same browser (the
    independent review, 2026-11-11)."""
    import page_db
    doc = (db.get("work") or {}).get(page_db.safe_id(wid))
    if doc is None:
        raise KeyError(f"no work {wid!r} in the dump; read work again")
    d = doc["data"]
    sess = dict(d.get("computer_session") or {})
    # Which chats: the one named (`session`), else every one `waiting` lists for this work to
    # put away, which is what a starter made before it named them has just archived, else
    # the newest (local review 9).
    names = {session} if session else \
        {f["session"] for f in waiting(db, now)["finished"] if f["work"] == page_db.safe_id(wid)} \
        or {sess.get("id")}

    def mark(x: dict) -> dict:
        x = dict(x)
        if refused:
            x["archive_refused"] = _stamp(now)
        else:
            x["archived_at"] = _stamp(now)
            x.pop("archive_refused", None)
        return x
    fields: dict = {}
    if sess.get("id") in names or not sess.get("id"):
        fields["computer_session"] = mark(sess)
    earlier = [x for x in d.get("computer_earlier") or [] if isinstance(x, dict)]
    if any(x.get("id") in names for x in earlier):
        fields["computer_earlier"] = [mark(x) if x.get("id") in names else x for x in earlier]
    if not fields:
        fields["computer_session"] = mark(sess)
    w = page_db.Writes(out_dir)
    w.add("update", "work", wid, fields, if_version=doc["version"])
    if dump_dir:
        # So a chat started for the same work in this wake is pinned past it, and keeps it put
        # away (started keeps the earlier one).
        page_db._keep_dump(dump_dir, "work", wid, dict(d, **fields), int(doc["version"] or 1) + 1)
    return w.save("computer-archived")


# ------------------------------------------------------------------ measured, never guessed

_PAGE_KINDS = (("experience", re.compile(r"linkedin\.com/in/[^/]+/details/experience")),
               ("education", re.compile(r"linkedin\.com/in/[^/]+/details/education")),
               ("profile", re.compile(r"linkedin\.com/in/[^/?#]+/?(?:[?#]|$)")),
               ("people search", re.compile(r"linkedin\.com/search/results/people")),
               ("company", re.compile(r"linkedin\.com/company/")),
               ("sign-in", re.compile(r"linkedin\.com/(?:login|authwall|checkpoint|uas/login)")))
_STAGE = re.compile(r"app\.py pin .*?--stage[ =]\"?([\w-]+)")
# Where a run pinned no stage, its own steps mark them (network.md "The run, in order"): a
# people search or candidates.py is `find`, a profile read is `read`, saving notes is
# `write`, the InMail choice is `check`. A run's time was one number, so nobody could tell
# whether the searching or the reading took it (2026-11-10).
_NET_STAGE = ((re.compile(r"candidates\.py\s+(?:order|search|check|employers)\b"), "find"),
              (re.compile(r"reading\.py\s+(?:next|read|people|extractor)\b"), "read"),
              (re.compile(r"reading\.py\s+(?:drafts?|batch)\b"), "write"),
              (re.compile(r"inmail_pick\.py\b"), "check"))
_PAGE_STAGE = {"people search": "find", "company": "find", "profile": "read",
               "experience": "read", "education": "read"}


def page_kind(url: str) -> str:
    for kind, rx in _PAGE_KINDS:
        if rx.search(str(url or "")):
            return kind
    return "linkedin, other" if "linkedin.com" in str(url or "") else "other site"


def measure(file: str, since: str = "") -> dict:
    """What a run took, counted from its own transcript (claude_surfaces: session-usage):
    {wall_s, stages: {stage: s}, tools: {name: n}, calls, pages: {kind: n}, web_searches,
    tokens: {...}, est_usd}. `since`: count only from this time (the work's claim)."""
    import helper_usage
    t0 = _time(since) if since else None
    first = last = None
    tools: dict = {}
    pages: dict = {}
    searches = 0
    marks: list = []
    steps: list = []                     # the stages a run's own steps mark, where none is pinned
    try:
        fh = open(file, encoding="utf-8", errors="replace")
    except OSError:
        return {}
    with fh:
        for line in fh:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            at = _time(ev.get("timestamp"))
            if at is None or (t0 and at < t0):
                continue
            first = first or at
            last = at
            msg = ev.get("message") if isinstance(ev.get("message"), dict) else {}
            for part in msg.get("content") or [] if isinstance(msg.get("content"), list) else []:
                if not isinstance(part, dict):
                    continue
                if part.get("type") == "server_tool_use" and part.get("name") == "web_search":
                    searches += 1
                if part.get("type") != "tool_use":
                    continue
                name = str(part.get("name") or "")
                tools[name] = tools.get(name, 0) + 1
                inp = part.get("input") if isinstance(part.get("input"), dict) else {}
                if name == "WebSearch":
                    searches += 1
                step = ""
                if name.endswith("navigate") or name.endswith("__navigate"):
                    kind = page_kind(inp.get("url"))
                    pages[kind] = pages.get(kind, 0) + 1
                    step = _PAGE_STAGE.get(kind, "")
                cmd = str(inp.get("command") or "")
                m = _STAGE.search(cmd)
                if m:
                    marks.append((at, m.group(1)))
                step = step or next((st for rx, st in _NET_STAGE if rx.search(cmd)), "")
                if step and (not steps or steps[-1][1] != step):
                    steps.append((at, step))
    if first is None:
        return {}
    marks = marks or steps
    stages: dict = {}
    for i, (at, name) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else last
        stages[name] = stages.get(name, 0) + int((end - at).total_seconds())
    tok = helper_usage.totals(file, since)
    return {"wall_s": int((last - first).total_seconds()), "stages": stages,
            "tools": dict(sorted(tools.items(), key=lambda kv: -kv[1])),
            "calls": sum(tools.values()), "pages": pages,
            "linkedin_pages": sum(n for k, n in pages.items() if k != "other site"),
            "web_searches": searches,
            "tokens": {k: tok[k] for k in ("input", "cache_write", "cache_read", "output")},
            "est_usd": round(helper_usage.estimate(tok), 2)}


def runs_path() -> str:
    import person
    return os.path.join(person.state(), *RUNS_FILE)


def _runs() -> list:
    try:
        with open(runs_path(), encoding="utf-8") as fh:
            got = json.load(fh)
    except (OSError, ValueError):
        return []
    runs = got.get("runs") if isinstance(got, dict) else None
    return [r for r in runs or [] if isinstance(r, dict)]


def record_run(wid: str, kind: str, usage: dict, now: dt.datetime) -> None:
    """Kept in documents/computer_runs.json ({"runs": [...]}, merged entry by entry by
    tools/merge_state.py), only ever added to, RUNS_KEEP_DAYS long."""
    path = runs_path()
    cut = _stamp(now - dt.timedelta(days=RUNS_KEEP_DAYS))
    runs = [r for r in _runs() if str(r.get("at") or "") >= cut and r.get("work") != wid]
    runs.append(dict(usage, work=wid, kind=kind, at=_stamp(now)))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"runs": sorted(runs, key=lambda r: str(r.get("at") or ""))}, fh, indent=1,
                  ensure_ascii=False, sort_keys=True)
        fh.write("\n")


def usage_line(u: dict) -> str:
    """The run in one plain line, for its card and the brief."""
    if not u:
        return ""
    mins = max(1, round(u.get("wall_s", 0) / 60))
    cost = f", about ${u['est_usd']:.2f}" if u.get("est_usd") else ""
    return (f"Took {mins} min: {u.get('calls', 0)} steps, {u.get('linkedin_pages', 0)} LinkedIn "
            f"pages, {u.get('web_searches', 0)} web searches{cost}.")


def trend(today: dt.date, days: int = 7) -> str:
    """The brief's line on the computer runs of the last `days`, against the week before."""
    runs = _runs()
    if not runs:
        return ""

    def window(lo: int, hi: int) -> list:
        a = (today - dt.timedelta(days=hi)).isoformat()
        b = (today - dt.timedelta(days=lo)).isoformat()
        return [r for r in runs if a < str(r.get("at") or "")[:10] <= b]
    now_, before = window(0, days), window(days, 2 * days)
    if not now_:
        return ""

    def med(rs, key):
        vals = [float(r.get(key) or 0) for r in rs]
        return statistics.median(vals) if vals else 0
    mins = round(med(now_, "wall_s") / 60)
    line = (f"Your computer did {len(now_)} LinkedIn run{'s' if len(now_) != 1 else ''} this "
            f"week: about {mins} min, {round(med(now_, 'calls'))} steps and "
            f"{round(med(now_, 'linkedin_pages'))} LinkedIn pages each")
    cost = med(now_, "est_usd")
    line += f", about ${cost:.2f} each" if cost else ""
    # Where the time went: the searching (`find`) against the profile reads (`read`).
    split = [(round(statistics.median([float((r.get("stages") or {}).get(st) or 0)
                                       for r in now_]) / 60), words)
             for st, words in (("find", "searching"), ("read", "reading profiles"))]
    if any(r.get("stages") for r in now_) and any(m for m, _w in split):
        line += ", " + " and ".join(f"{m} min {w}" for m, w in split)
    if before:
        was = round(med(before, "wall_s") / 60)
        if was and was != mins:
            line += f" ({'down' if mins < was else 'up'} from {was} min the week before)"
    return line + "."


# ------------------------------------------------------------------ the daily check


def _triggers(triggers) -> list[dict]:
    if isinstance(triggers, dict):
        triggers = triggers.get("triggers") or triggers.get("data") or []
    return [t for t in triggers or [] if isinstance(t, dict)]


def bound_to(chat: str, triggers) -> list[dict]:
    """The scheduled tasks that are on and fire into `chat` (list_triggers' answer)."""
    return [t for t in _triggers(triggers) if chat and t.get("persistent_session_id") == chat
            and t.get("enabled", True) is not False]


def trust_check(chat: str, triggers) -> list[str]:
    """Before a chat approves computer access (confirm_repository_trust), which ties it to the
    person's own devices for good: every scheduled task that fires into it is moved to a chat
    of its own made with the person's copy as its source, or it fails from then on with access
    denied, the person told only by a "routine failed" push (2026-11-09). Never a fresh chat a
    run: one a scheduled task starts has no copy attached, no add_repo and no way to clone it,
    and failed on its first run (a person's copy, 2026-11-10). The brief needs no connectors
    (claude_surfaces: routine-connectors), so the field is left out (some refuse it)."""
    tasks = bound_to(chat, triggers)
    if not tasks:
        return ["trust: ok, no scheduled task fires into this chat"]
    import routines
    brief = any(routines._is_brief_prompt(str(t.get("prompt") or "")) or
                "brief" in str(t.get("name") or "").lower() for t in tasks)
    # The brief's own chat (routines.brief_chat_call), which the rest join: one chat made.
    home = routines.brief_chat_call()
    if not brief:
        home = dict(home, title="Last Job Search \u00b7 Scheduled runs",
                    prompt="This chat runs the job search's scheduled tasks. Nothing to do now.")
    out = [f"first, once: create_session {json.dumps(home, ensure_ascii=False)}; its id is "
           "<home> below (a chat of its own with the copy attached, never the one approving "
           "computer access)"]
    for t in tasks:
        call = {"name": t.get("name"), "prompt": t.get("prompt") or "<its prompt, as get_trigger "
                "shows it>", "persistent_session_id": "<home>",
                "initiation": "own_followup"}
        if t.get("cron_expression"):
            call["cron_expression"] = t["cron_expression"]
        elif t.get("run_once_at"):
            call["run_once_at"] = t["run_once_at"]
        is_brief = (routines._is_brief_prompt(str(t.get("prompt") or "")) or
                    "brief" in str(t.get("name") or "").lower()) and t.get("cron_expression")
        out.append(f"move {t.get('id')}: create_trigger {json.dumps(call, ensure_ascii=False)}, "
                   f"then update_trigger {{\"trigger_id\": \"{t.get('id')}\", \"enabled\": "
                   "false}} (turned off and kept, never deleted)" +
                   (", then python3 tools/routines.py record --session <home> --trigger <the new "
                    f"id> --cron \"{t['cron_expression']}\" --own-chat" if is_brief else ""))
    return out


def trusted(chat: str, today: dt.date) -> str:
    """Kept, dated, in profile/place.json: the chat that approved computer access, so the daily
    check can see a scheduled task bound to it later."""
    import person
    import place
    if not person.exists("person.json"):
        return "trusted: no profile here, nothing written"
    got = dict(place.place_record(), computer_trusted_chat=chat,
               computer_trusted_on=today.isoformat())
    with open(person.path(place.PLACE_FILE), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(got, fh, indent=2)
        fh.write("\n")
    return f"trusted: {chat} on {today.isoformat()}"


# The day the person was last told their computer has not been seen (profile/said_once.json).
GONE_SAID = "computer-gone-said"
GONE_SAY_LINE = ("computer: say it in the message, one line, in these words: \"" + SAY["gone"]
                 + "\" The page's Settings has the steps.")


def gone_said() -> str:
    """When the person was last told their computer has not been seen, or ""."""
    try:
        import app_setup
        return str(app_setup.said_once().get(GONE_SAID) or "")
    except Exception:  # noqa: BLE001  no profile here: never said
        return ""


def check(db: dict, now: dt.datetime, envs=None, version: str = "", triggers=None,
          locked: str = "") -> list[str]:
    """What the day's sync and the brief say about the computer, for Claude: each line names
    what is wrong and the one way back, or nothing at all when there is nothing to do.
    `triggers`: list_triggers' answer; `locked`: the chat that approved computer access."""
    st = state(db, now, envs=envs, version=version)
    beat_ = heartbeat(db)
    out = []
    for t in bound_to(locked, triggers):
        out.append(f"computer: the scheduled task {t.get('name')!r} fires into a chat that "
                   "approved computer access, so it fails; move it: python3 tools/computer.py "
                   f"trust-check --chat {locked} --triggers - with list_triggers' answer, read "
                   "now, on standard input, and do what "
                   "it prints.")
    if st["state"] == "signed_out":
        # First in the brief, whatever waits: a sign-out found only when a job stopped was
        # found by the maintainer checking, hours later (2026-11-10).
        out.append("computer: first line of the message, before the headline, in these words: "
                   f"\"{st['line']}\"")
    if st["card"]:
        out.append(f"computer: work waits for the computer and the person is needed: "
                   f"{st['line']} The page's To do card says so; say it in one line.")
    elif st["waiting"] and st["state"] not in ("ready", "working"):
        out.append(f"computer: work waits for the computer: {st['line']}")
    if beat_ and st["state"] == "gone":
        out.append("computer: not seen for a week; its chat, folder or scheduled task may have "
                   "been deleted. The one way back: python3 tools/claude_surfaces.py steps "
                   "remote-control-settings --system " + (st.get("system") or "all")
                   + ", then the next work for the computer starts a new chat there by itself.")
        # Said to the person once a week while it lasts: only Claude was told, and the person
        # heard nothing for days (the maintainer's copy, 2026-12-08). Not every day: someone
        # who stopped using their computer for this is not told so each morning. A week from
        # the day it was last said (GONE_SAID), never a fixed weekday: a brief on weekdays only
        # never said it when that day fell at the weekend (the review of 4.20.0).
        last = _time(gone_said())
        if last is None or (now - last).total_seconds() >= 7 * 86400 - 3600:
            out.append(GONE_SAY_LINE)
    # No scheduled task is made or asked for: one started a Claude run every hour the app was
    # open, waiting work or not, for what the cloud already starts on the computer when work
    # waits (the maintainer, 2026-11-09: "this sounds like it could be incredibly expensive").
    if st.get("behind"):
        out.append("computer: the computer's copy is on an older version: its next chat takes "
                   "the update when it starts.")
    return out


# ------------------------------------------------------------------ memory and shells


def memory_files(root: str, home: str | None = None, pathmod=None, env=None) -> list[str]:
    """The auto memory a chat in this copy may load (code.claude.com/docs/en/memory: each
    project's at ~/.claude/projects/<project>/memory/), for this folder and the folders above
    it a chat may have been started in. `pathmod` is the computer's own path rules (ntpath
    for a Windows folder, C:\\Users\\... named C--Users-...), `env` its environment: both
    this computer's by default."""
    pathmod = pathmod or os.path
    env = os.environ if env is None else env
    base = env.get("CLAUDE_CONFIG_DIR") or os.path.join(home or os.path.expanduser("~"), ".claude")
    names = set()
    path = pathmod.abspath(root) if pathmod is os.path else pathmod.normpath(root)
    while True:
        names.add(re.sub(r"[^A-Za-z0-9]", "-", path))
        parent = pathmod.dirname(path)
        if parent == path:
            break
        path = parent
    out = []
    for name in sorted(names):
        out += sorted(glob.glob(os.path.join(base, "projects", name, "memory", "*.md")))
    local = os.path.join(root, "CLAUDE.local.md")
    return out + ([local] if os.path.isfile(local) else [])


# An old note about the app's updates, read more widely than learned.known_settings reads a rule.
# That reader WRITES the setting, so it reads only what is said plainly: a misreading flipped a
# person's setting on 2026-11-10. A note in a chat's memory is only ever judged against a setting
# the person wrote, which wins, so here any note about the app's updates that holds them back
# goes where they come by themselves, and any that takes them without asking goes where they
# wait for the person's word. Chats kept obeying the October rule in November, in words the
# narrow reader missed: "If an update is waiting, say so in one plain line and wait.", "Ask
# before taking app updates", "app_updates is when_asked" (the maintainer, 2026-11-11).
UPDATES_SETTING = "profile/person.json app_updates"
# About the app's updates on its own: the app, sync_app, the app's updates or new version,
# taking or merging updates, master. Never an update to their resume, a contact or a person.
_NOTE_APP = re.compile(
    r"\bapp_updates\b|\bsync_app\b|"
    r"\bapp(?:'s|s)?\s+(?:own\s+)?(?:updates?|upgrades?|new\s+versions?|releases?)\b|"
    r"\b(?:updates?|upgrades?|new\s+versions?|releases?)\s+(?:to|of|for|from)\s+the\s+app\b|"
    r"\bthe\s+app\s+(?:to\s+)?updat\w*|\bupdat\w*\s+the\s+app\b|"
    r"\b(?:tak|merg|pull|fetch|bring)\w*\s+(?:in\s+)?(?:the\s+app'?s\s+)?master\b|"
    r"\b(?:an?|the|any|new)\s+(?:app\s+)?updates?\s+(?:is|are|'s)\s+"
    r"(?:waiting|available|pending|ready|out|in)\b|"
    r"\b(?:tak|merg|appl|accept|install)\w*\s+(?:in\s+)?(?:the\s+|an\s+|any\s+|new\s+|its\s+)?"
    r"updates?\b(?!\s+(?:to|on|of|for|in|into|from|about|with)\s+(?!the\s+app\b))",
    re.I)
# An update that is theirs, never the app's: a status update to a recruiter, their resume's.
_NOTE_THEIRS = re.compile(
    r"\b(?:status|progress|weekly|daily|quick|job|application|resume|cv|profile|contact|linkedin|"
    r"tracker|page|brief)\s+updates?\b|"
    r"\bupdat\w*\s+(?:to|on|for|about|with|from)\s+(?!the\s+app\b)(?:my|his|her|their|your|a|an|"
    r"the|this|that)\b", re.I)
# The update itself waiting is no instruction to wait: "If an update is waiting, ..."
_NOTE_STATE = re.compile(r"\b(?:is|are|'s|be|been|sits?|sitting|still)\s+(?:waiting|pending)\b",
                         re.I)
# Taken on their word ("when he says update, take it") is neither holding back nor by itself.
_NOTE_ON_WORD = re.compile(r"\b(?:when|whenever|if|once|after|as soon as)\s+(?:he|she|they|i|"
                           r"the person|you)\s+(?:says?|said|asks?|asked|tells?|told)\b", re.I)
_NOTE_HOLDS = re.compile(
    r"\bwait(?:s|ed)?\b|\bwaiting\s+(?:for|on|until|till)\b|"
    r"\bhold\w*\s+(?:\w+\s+){0,2}(?:back|off)\b|"
    r"\bask(?:s|ing)?\s+(?:him|her|them|me|you|the person|first|before|whether|if|about|for)\b|"
    r"(?:^|[:;,(]\s*|\b(?:and|then|first|always)\s+)ask\b|"
    r"\bcheck\w*\s+with\b|\bconfirm\w*\s+(?:with|first|before)\b|"
    r"\b(?:his|her|their|my|your|the person'?s)\s+(?:word|ok|okay|yes|say-?so|go-?ahead|approval|"
    r"permission|sign-?off|consent)\b|\bpermission\b|\bgo-?ahead\b|"
    r"\b(?:until|unless|till|before|only\s+(?:when|if|after|once|on))\b[^.;]{0,50}\b(?:he|she|"
    r"they|i|the person|you)\s+(?:says?|said|asks?|asked|tells?|told|gives?|gave|decides?|"
    r"agrees?|confirms?|approves?|wants?)\b|"
    r"\bwhen[_ ]asked\b|"
    r"\b(?:never|don'?t|do not|not)\s+(?:\w+\s+){0,2}(?:take|taking|merge|merging|pull|pulling|"
    r"apply|install|accept)\b",
    re.I)
_NOTE_TAKES = re.compile(
    r"\bby\s+(?:them|it)sel(?:f|ves)\b|\bautomatic\w*\b|\bauto\b|\bon\s+(?:its|their)\s+own\b|"
    r"\b(?:right|straight)\s+away\b|\bas\s+(?:soon\s+as\s+)?(?:they|it|one)\s+(?:comes?|lands?|"
    r"arrives?)\b|\b(?:always|just)\s+(?:take|merge|pull|apply|install)\b|"
    r"\bwithout\s+(?:first\s+)?(?:asking|being\s+asked|waiting|checking)\b",
    re.I)


def _about_updates(text: str) -> bool:
    """Are these words about the app's updates? Read the way learned reads a rule, and never
    where the update is the person's own (their resume's, a status update, one a recruiter
    sends)."""
    import learned
    if _NOTE_APP.search(text or ""):
        return True
    return not _NOTE_THEIRS.search(text or "") and learned.about_app_updates(text or "")


def note_says(text: str, about: bool = False) -> set:
    """What a note in a chat's memory says about how the app's updates come, read sentence by
    sentence: "when_asked" where it holds them back (waits, asks, needs their word), "auto"
    where it takes them without asking; both, or neither. A sentence counts only where it is
    about the app's updates, or `about` says the note is (filed under that name or heading)."""
    import learned
    got = set()
    for s in learned._SENTENCE.split(text or ""):
        if not s.strip() or not (about or _about_updates(s)):
            continue
        said = learned.updates_said(s)
        if said:
            got.add(said)
            continue
        rest = _NOTE_STATE.sub(" ", s)
        if re.search(r"\b(?:never|don'?t|do not|not|no)\b[^.;]{0,60}\bwithout\b", rest, re.I):
            got.add("when_asked")          # "never take master without his word": both "not"s
            continue
        off = learned._WAIT_OFF.sub(" ", learned._ASK_OFF.sub(" ", rest))
        if _NOTE_HOLDS.search(off):
            got.add("when_asked")
        elif (learned.not_asked(rest) or _NOTE_TAKES.search(off)) and not _NOTE_ON_WORD.search(off):
            got.add("auto")
    return got


def _named_for_updates(f: str, text: str) -> bool:
    """A memory file filed under the app's updates, by its file name or its frontmatter's name
    (code.claude.com/docs/en/memory: a topic file per subject): its body is about them though
    no line of it says so ("Wait for him to say so.")."""
    m = _FRONT.match(text or "")
    named = re.search(r"^name:\s*(.+)$", m.group(0), re.M) if m else None
    for words in (re.sub(r"[_\-.]+", " ", os.path.splitext(os.path.basename(f))[0]),
                  named.group(1) if named else ""):
        if words and (_NOTE_APP.search(words) or re.search(r"\bupdat", words, re.I)) \
                and not _NOTE_THEIRS.search(words) \
                and not re.search(r"\b(?:resume|cv|cover|letter|contact|status|linkedin|"
                                  r"tracker|profile|page|job|application)s?\b", words, re.I):
            return True
    return False


def _paragraphs(text: str) -> list[str]:
    return re.split(r"(\n\s*\n|\n(?=[-*] ))", text)


def _readings(f: str, text: str) -> tuple[bool, list[set]]:
    """(the whole file is about the app's updates, what each paragraph of it says): a
    paragraph's readings are (setting, value) pairs, learned.known_settings' own and, for the
    app's updates, this side's wider ones (note_says). A heading about the app's updates makes
    the paragraphs under it about them, until the next heading."""
    import learned
    whole = _named_for_updates(f, text)
    parts = _paragraphs(text)
    out, under = [], False
    for i in range(0, len(parts), 2):
        para = parts[i]
        head = re.match(r"^\s*#+\s+(.*)$", para.strip().splitlines()[0]) if para.strip() else None
        if head:
            under = _about_updates(head.group(1)) or bool(re.search(r"\bupdat", head.group(1), re.I)
                                                            and not _NOTE_THEIRS.search(head.group(1)))
        said = set(learned.known_settings("other", para, ""))
        said |= {(UPDATES_SETTING, v) for v in note_says(para, about=whole or under)}
        out.append(said)
    return whole, out


def memory_conflicts(root: str, home: str | None = None, settings: dict | None = None) -> list[dict]:
    """Each chat memory that says otherwise than the person's settings in profile/, which win:
    [{file, setting, memory_says, setting_says}]. Read only: an old note on a computer ("only
    update when I say") was obeyed over the person's current setting, and rewriting it from a
    chat was blocked (2026-11-09); the start step now removes it (memory_remove)."""
    if settings is None:
        # Only what the person wrote: with no app_updates in person.json (a computer's copy not
        # yet up to date with it) the page reads "auto", and a note saying updates come when
        # they say, which was their choice, was taken for one that disagrees and removed
        # (the maintainer's Mac, 2026-11-11).
        import person
        try:
            written = str(person.get("app_updates", "") or "").strip().lower()
        except Exception:  # noqa: BLE001  no profile here: nothing to compare with
            written = ""
        settings = {"profile/person.json app_updates": written} if written in ("auto", "when_asked") else {}
    out = []
    for f in memory_files(root, home):
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        for said in _readings(f, text)[1]:
            for name, value in sorted(said, key=str):
                have = settings.get(name)
                if have is not None and value != have:
                    out.append({"file": f, "setting": name, "memory_says": value,
                                "setting_says": have})
    seen, unique = set(), []
    for c in out:
        k = (c["file"], c["setting"])
        if k not in seen:
            seen.add(k)
            unique.append(c)
    return unique


# A setting in plain words, for the one line the person hears when a note about it is removed.
PLAIN_SETTINGS = {
    "profile/person.json app_updates": {"when_asked": "updates come only when you say",
                                        "auto": "updates come by themselves"},
}
_FRONT = re.compile(r"\A---\n.*?\n---\n?", re.S)


def _plain(setting: str, value) -> str:
    return PLAIN_SETTINGS.get(setting, {}).get(value, "") or f"{setting.split()[-1]} is {value}"


def _substance(text: str) -> str:
    """What a memory file says once its frontmatter and headings are set aside."""
    body = _FRONT.sub("", text or "", count=1)
    return "\n".join(ln for ln in body.splitlines() if ln.strip() and not ln.lstrip().startswith("#"))


def memory_remove(conflicts: list[dict]) -> tuple[list[dict], list[dict]]:
    """Take each note that disagrees with the person's settings out of the chat memory that
    holds it, once, as the start step finds it: (removed, still there). A note kept and only
    reported was met again by every chat on the computer (the maintainer's computer,
    2026-11-10). Only the note goes: the rest of the file stays as it was, and a file left
    with nothing but its heading or frontmatter goes with its line in MEMORY.md, the folder's
    index (code.claude.com/docs/en/memory: "Auto memory files are plain markdown you can edit
    or delete at any time"). A file filed under the app's updates (_named_for_updates) is that
    one note, and goes whole. Where the file cannot be written, the note is still there."""
    removed, left = [], []
    by_file: dict[str, list[dict]] = {}
    for c in conflicts:
        by_file.setdefault(c["file"], []).append(c)
    for f, cs in by_file.items():
        wrong = {(c["setting"], c["memory_says"]) for c in cs}
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            parts = _paragraphs(text)
            whole, said = _readings(f, text)
            keep = []
            for i in range(0, len(parts), 2):
                para, sep = parts[i], parts[i + 1] if i + 1 < len(parts) else ""
                if said[i // 2] & wrong:
                    continue
                keep.append(para + sep)
            rest = "" if whole and len(keep) < len(said) else "".join(keep)
            if not _substance(rest):
                os.remove(f)
                index = os.path.join(os.path.dirname(f), "MEMORY.md")
                name = os.path.basename(f)
                if name != "MEMORY.md" and os.path.isfile(index):
                    with open(index, encoding="utf-8", errors="replace") as fh:
                        lines = fh.read().splitlines(keepends=True)
                    kept = [ln for ln in lines if name not in ln]
                    if kept != lines:
                        with open(index, "w", encoding="utf-8", newline="") as fh:
                            fh.write("".join(kept))
            else:
                with open(f, "w", encoding="utf-8", newline="") as fh:
                    fh.write(rest.rstrip("\n") + "\n")
            removed += cs
        except OSError:
            left += cs
    return removed, left


def memory_said(removed: list[dict], left: list[dict], told_before: bool = False) -> str:
    """The start step's line about the notes memory_remove took out or could not: for Claude,
    with the one line the person hears, in plain words, once."""
    if not removed and not left:
        return ""
    c = (left or removed)[0]
    old, now = _plain(c["setting"], c["memory_says"]), _plain(c["setting"], c["setting_says"])
    if left:
        if told_before:
            return ("An old note in this chat's memory still disagrees with the person's settings "
                    "in profile/, and could not be removed here. The settings win: follow "
                    "profile/, never the note. The person was told how to remove it: say nothing.")
        try:
            import claude_surfaces
            how = " " + claude_surfaces.say("memory-remove-note")
        except Exception:  # noqa: BLE001  the line goes without the steps
            how = ""
        return ("An old note in this chat's memory disagrees with the person's settings in "
                "profile/, and it could not be removed here. The settings win: follow profile/, "
                "never the note. Tell the person once, in one line: \"An old note in Claude's "
                f"memory on this computer says {old}, but your setting says {now}, and your "
                f"setting is what counts.{how}\"")
    return ("An old note in this chat's memory disagreed with the person's settings in profile/ "
            "and is removed now. Follow profile/. Tell the person once, in one line: \"I removed "
            f"an old note on this computer that said {old}: your setting says {now}.\"")


# Patterns that run differently in zsh, the Mac's shell, and bash: unquoted words zsh does not
# split, bash-only builtins and arrays. A loop of fifty fixes all "failed" on a Mac because
# `set -- $kv` kept the whole pair in $1 (2026-11-09).
SHELL_TRAPS = (
    (re.compile(r"\bset\s+--\s+\$\w"), "set -- $var splits words in bash only"),
    (re.compile(r"\bfor\s+\w+\s+in\s+\$\{?\w+\}?\s*;"), "for x in $var splits words in bash only"),
    (re.compile(r"\$\{?\w+\[0\]"), "arrays count from 1 in zsh"),
    (re.compile(r"\b(?:read\s+-a|mapfile|readarray|declare\s+-A|shopt)\b"), "bash-only builtin"),
    (re.compile(r"\becho\s+-e\b"), "echo -e differs between shells"),
)


def shell_problems(cmd: str) -> list[str]:
    """Why `cmd` would not run the same in zsh and bash, or [] (one wrapped in bash -c is
    fine)."""
    text = str(cmd or "")
    if re.match(r"\s*bash\s+-c\s", text):
        return []
    return [why for rx, why in SHELL_TRAPS if rx.search(text)]


# ------------------------------------------------------------------ the command line


def _load_json(path: str):
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


# list_triggers' answer, as a chat passes it: on standard input (`--triggers -`), or a file it
# saved. Nothing else writes that file, so one saved days before, after the tasks had moved
# to other chats, still said a task fired into the chat that approved computer access, and the
# steps would have moved it a second time (a person's chats, 2026-12). A file saved over
# STALE_LISTING_S ago, or a listing naming a run due more than STALE_RUN_S before now (it
# has fired since, so the listing predates it), is out of date: said so, and never used.
STALE_LISTING_S = 30 * 60
STALE_RUN_S = 60 * 60
LISTING_OLD = ("computer: the list of scheduled tasks given ({why}) is out of date, so nothing "
               "about scheduled tasks was judged from it. Read list_triggers again now and pass "
               "it straight in: --triggers - with its answer on standard input (a quoted "
               "heredoc), never a file saved earlier.")


def _listing_age(data, now: dt.datetime) -> str:
    """Why a listing's own contents show it is old (a run it names as next is long past), or
    "" when they do not."""
    for t in _triggers(data):
        if t.get("enabled") is False or not t.get("cron_expression"):
            continue
        at = t.get("next_run_at") or t.get("next_run")
        try:
            when = _time(str(at)) if at else None
        except Exception:  # noqa: BLE001  unreadable: not evidence either way
            when = None
        if when is not None and (now - when).total_seconds() > STALE_RUN_S:
            return f"it names a run due {when.isoformat(timespec='minutes')} as still to come"
    return ""


def load_listing(path: str, now: dt.datetime | None = None, stdin=None) -> tuple:
    """(list_triggers' answer or None, why it is out of date or ""). `-` reads standard
    input, which is always today's."""
    now = now or dt.datetime.now(dt.timezone.utc)
    if not path:
        return None, ""
    if path == "-":
        try:
            data = json.loads((stdin or sys.stdin).read() or "null")
        except ValueError:
            return None, ""
    else:
        try:
            age = dt.datetime.now(dt.timezone.utc).timestamp() - os.path.getmtime(path)
        except OSError:
            return None, ""
        if age > STALE_LISTING_S:
            return None, f"saved {int(age // 60)} minutes ago"
        data = _load_json(path)
    why = _listing_age(data, now)
    return (None, why) if why else (data, "")


def _works_on() -> str:
    try:
        import place
        return place.works_on()
    except Exception:  # noqa: BLE001
        return ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("beat")
    p.add_argument("dump")
    p.add_argument("--name", default="", help="kept for callers that pass it: the computer's "
                                               "own name is worked out here (this_computer)")
    p.add_argument("--browser", default="none", choices=BROWSER)
    p.add_argument("--linkedin", default="unknown", choices=LINKEDIN)
    p.add_argument("--cookies", default="unknown", choices=COOKIES)
    p.add_argument("--read", default="none", choices=READS)
    p.add_argument("--chat", default="")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    for name in ("state", "waiting", "check"):
        p = sub.add_parser(name)
        p.add_argument("dump")
        p.add_argument("--envs", default="", help="list_environments' answer, saved to a file")
        p.add_argument("--folders", default="", help="list_computer_folders' answer, saved")
        p.add_argument("--triggers", default="",
                       help="list_triggers' answer: - for standard input, or a file just saved")
        p.add_argument("--now", default=None)
    p = sub.add_parser("route")
    p.add_argument("dump")
    p.add_argument("--chat", default="")
    p.add_argument("--envs", default="")
    p.add_argument("--folders", default="", help="list_computer_folders' answer, saved")
    p.add_argument("--tools", default="", help="this chat's tool names, comma separated")
    p.add_argument("--now", default=None)
    p = sub.add_parser("bell-file", help="write the computer starter's bell page")
    p.add_argument("path")
    p.add_argument("--for", dest="of", default="starter", choices=("starter", "listener"),
                   help="whose bell: the starter's, or the computer's own chat's")
    p.add_argument("--now", default=None)
    p = sub.add_parser("listener-ready", help="this chat on the computer published its bell: "
                                               "the computer's own chat now")
    p.add_argument("dump")
    p.add_argument("--chat", required=True)
    p.add_argument("--bell", required=True)
    p.add_argument("--computer", default="", help="worked out here where not given")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p.add_argument("--setup", action="store_true", help="the chat that set the computer up")
    p = sub.add_parser("listener-named", help="the computer's own chat says the name it has now")
    p.add_argument("dump")
    p.add_argument("--title", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("become-listener", help="the chat that set the computer up stays as its "
                                                "own chat")
    p.add_argument("dump")
    p.add_argument("--chat", required=True)
    p.add_argument("--file", required=True, help="where its bell page is written")
    p.add_argument("--now", default=None)
    p = sub.add_parser("listener-rung", help="the computer's own chat's bell was republished")
    p.add_argument("dump")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("listener-woke", help="the computer's own chat was woken: what it does")
    p.add_argument("dump")
    p.add_argument("--chat", required=True)
    p.add_argument("--file", default="", help="where its own bell page is written")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("listener-steps", help="what the computer's own chat does on each wake")
    p.add_argument("--chat", default="")
    p = sub.add_parser("listener-wait", help="the computer's own chat's one background wait: "
                                              "ends only when work is rung for it")
    p.add_argument("--chat", required=True)
    p.add_argument("--again", action="store_true",
                   help="started again after a wait stopped at a time limit")
    p = sub.add_parser("keep-alive", help="a scheduled task made before: does nothing now")
    p.add_argument("dump")
    p.add_argument("--file", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("starter-made", help="a computer starter was asked for")
    p.add_argument("dump")
    p.add_argument("--session", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("starter-ready", help="the starter published its bell")
    p.add_argument("dump")
    p.add_argument("--chat", required=True)
    p.add_argument("--bell", required=True)
    p.add_argument("--watching", default="", choices=("", "yes", "no"),
                   help="yes only where an answer said this chat watches its bell")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("rung", help="the starter's bell was republished")
    p.add_argument("dump")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("starter-woke", help="the starter was woken and is at work")
    p.add_argument("dump")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("starter-waits", help="the starter waits on the person (its Allow, its "
                                              "mode), or no longer does: asked on the page")
    p.add_argument("dump")
    p.add_argument("--on", required=True, choices=STARTER_ASKS + ("none",))
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("starter-mode", help="the starter's own mode, read at its wake: not in "
                                             "Auto, its card goes up and it starts nothing")
    p.add_argument("dump")
    p.add_argument("--mode", required=True, help="get_session's permission_mode, or none")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("starter-seen", help="what get_session said of a starter not answering")
    p.add_argument("dump")
    p.add_argument("--status", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("ring", help="wake the starter, where one is ready (a chat on the "
                                     "computer), or stay as the computer's own chat (--chat)")
    p.add_argument("dump")
    p.add_argument("--file", required=True)
    p.add_argument("--chat", default="", help="this chat's id: it may stay as the computer's "
                                              "own chat")
    p.add_argument("--now", default=None)
    p = sub.add_parser("tidy-folders", help="remove this computer's merged, clean chat folders")
    p.add_argument("dump", nargs="?", default="")
    p = sub.add_parser("saved-here", help="this chat's save is kept on the computer, not yet sent")
    p.add_argument("dump")
    p.add_argument("--chat", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("signed-in", help="a job's own sign-in question, answered once seen")
    p.add_argument("dump")
    p.add_argument("--work", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("signin-wait", help="LinkedIn signed out: wait, then say how to look")
    p.add_argument("dump")
    p.add_argument("--work", required=True)
    p.add_argument("--url", default="", help="kept for older prompts: never judged, since it was "
                                             "read before the wait")
    p.add_argument("--every", type=float, default=SIGNIN_LOOK_S, help="seconds to wait")
    p.add_argument("--now", default=None)
    p = sub.add_parser("signin-seen", help="what LinkedIn's feed showed just now in Claude's "
                                           "browser: signed in, or wait again")
    p.add_argument("dump")
    p.add_argument("--work", required=True)
    p.add_argument("--url", default="", help="the address after opening the feed, read now")
    p.add_argument("--title", default="", help="its title, read now")
    p.add_argument("--now", default=None)
    p = sub.add_parser("started")
    p.add_argument("dump")
    for k in ("--work", "--session", "--env", "--computer"):
        p.add_argument(k, required=True)
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("archived")
    p.add_argument("dump")
    p.add_argument("--work", required=True)
    p.add_argument("--refused", action="store_true",
                   help="archive_session refused: the chat is still at work")
    p.add_argument("--session", default="", help="the chat put away, as `waiting` named it")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("measure")
    p.add_argument("dump")
    p.add_argument("--work", required=True)
    p.add_argument("--chat", default="")
    p.add_argument("--transcript", default="", help="this chat's own session file (default: "
                                                     "the newest under ~/.claude/projects)")
    p.add_argument("--out", default="")
    p.add_argument("--now", default=None)
    p = sub.add_parser("trend")
    p.add_argument("--days", type=int, default=7)
    sub.add_parser("memory")
    p = sub.add_parser("archivable")
    p.add_argument("listing", help="the desktop app's list of its other chats, saved to a file")
    p.add_argument("--dump", default="", help="the page's meta: the computer's own chat is kept")
    p.add_argument("--chat", default="", help="this chat's id: where it is the computer's own "
                                              "chat, or is about to be, the one it replaces goes")
    p.add_argument("--now", default=None)
    p = sub.add_parser("shell")
    p.add_argument("command")
    p = sub.add_parser("steps", help="a screen's steps for the person's own computer")
    p.add_argument("id", help="the claude_surfaces entry, e.g. remote-control-settings")
    p.add_argument("dump", nargs="?", default="", help="the page's chats, for the heartbeat")
    p.add_argument("--envs", default="", help="list_environments' answer, saved to a file")
    p.add_argument("--folders", default="", help="list_computer_folders' answer, saved")
    p.add_argument("--page", action="store_true", help="worded for a card on the page")
    sub.add_parser("task", help="is the scheduled task on this computer, and how to make it")
    sub.add_parser("task-check", help="what a run of the scheduled task does")
    p = sub.add_parser("prompt", help="the whole prompt of a chat on the computer for one item")
    p.add_argument("--work", required=True)
    p.add_argument("--title", default="")
    p = sub.add_parser("ready", help="the computer side set up and tested: dated in place.json")
    p.add_argument("--name", default="", help="used only where the computer's own name cannot "
                                               "be worked out (this_computer)")
    p = sub.add_parser("trust-check", help="before computer access is approved in this chat")
    p.add_argument("--chat", required=True)
    p.add_argument("--triggers", required=True,
                   help="list_triggers' answer: - for standard input, or a file just saved")
    p.add_argument("--now", default=None)
    p = sub.add_parser("trusted", help="this chat approved computer access: kept, dated")
    p.add_argument("--chat", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "trust-check":
        listing, old = load_listing(a.triggers, _now(a.now))
        if old or listing is None:
            print(LISTING_OLD.format(why=old or "none could be read"))
            return 1
        print("\n".join(trust_check(a.chat, listing)))
        return 0
    if a.cmd == "listener-wait":
        try:
            line = listener_wait(a.chat, again=a.again)
        except Exception as e:  # noqa: BLE001  a wait that fails at once must never loop
            import time
            print(f"listener-wait: {e}", file=sys.stderr)
            time.sleep(LISTENER_WAIT_S)
            line = (f"keep: this chat's wait could not run, so its bell is the way in. Do steps "
                    f"1 and 2 that python3 tools/computer.py listener-steps --chat {a.chat} "
                    "prints, now: they keep its bell's watch and start this wait again.")
        print(line, flush=True)
        return 0
    import page_db
    if a.cmd == "trusted":
        import person
        print(trusted(a.chat, person.today()))
        return 0
    if a.cmd in ("task", "task-check", "prompt", "ready", "listener-steps"):
        import app_setup
        import person
        url = app_setup.page_record().get("url", "") or "<url>"
        if a.cmd == "listener-steps":
            print("\n".join(listener_steps(url, a.chat)))
        elif a.cmd == "task":
            if task_present():
                print("task: the scheduled task is on this computer")
            else:
                print("task: missing. Make it: " + json.dumps(task_spec(person.state()),
                                                              ensure_ascii=False))
        elif a.cmd == "task-check":
            print("\n".join(task_steps(url)))
        elif a.cmd == "prompt":
            owner, name = app_setup.origin()
            claim = app_setup.claimed_as(a.work)
            if claim:
                print(f"Claimed here as {claim}: pass --chat {claim} on every pin and done for "
                      f"{a.work}, read the page's work again (step 3) and carry on from its stage.")
            print(session_prompt(a.work, a.title or a.work, url,
                                 f"github.com/{owner}/{name}" if owner else "their job search"))
        elif a.cmd == "ready":
            print(ready(this_computer(a.name), person.today()))
            import app_listen
            if app_listen.chat_kind() != "cloud":
                # The chat that set the computer up stays as its own chat (become_listener).
                print(BECOME_NEXT.format(url=url))
        return 0
    if a.cmd == "trend":
        import person
        print(trend(person.today(), a.days))
        return 0
    if a.cmd == "archivable":
        import place
        try:
            with open(a.listing, encoding="utf-8") as fh:
                listing = fh.read()
        except OSError:
            listing = ""
        db = page_db.load(a.dump) if a.dump and os.path.isdir(a.dump) else {}
        when = _now(a.now)
        keep, old = keep_listener(db, a.chat, when)
        got = archivable(listing, bool(place.place_record().get("computer_ready")), when,
                         keep=keep, old_listener=old)
        print("\n".join(f"archive: {r['title']}" + (f" ({r['id']})" if r.get("id") else "")
                        for r in got) or "archivable: none")
        return 0
    if a.cmd == "memory":
        import person
        removed, left = memory_remove(memory_conflicts(person.state()))
        print(memory_said(removed, left) or "memory: nothing disagrees")
        return 0
    if a.cmd == "shell":
        got = shell_problems(a.command)
        print("\n".join(got) or "shell: runs the same in zsh and bash")
        return 1 if got else 0
    if a.cmd == "steps":
        # The person's computer's own steps, from what it reported (system_seen): its
        # heartbeat in the page's chats, else the cloud's lists of computers, else all three.
        import claude_surfaces
        db = page_db.load(a.dump) if a.dump and os.path.isdir(a.dump) else {}
        eid = claude_surfaces.for_system(a.id, system_seen(db, _load_json(a.envs),
                                                           _load_json(a.folders)))
        print("\n".join(claude_surfaces.steps(eid, page=a.page)))
        print(claude_surfaces.source(eid), file=sys.stderr)    # for Claude: never said
        for w in claude_surfaces.notes(eid):
            print(w, file=sys.stderr)
        return 0
    if a.cmd == "tidy-folders":
        root = os.path.dirname(_HERE)
        _git(root, "fetch", "-q", "origin")
        db = page_db.load(a.dump) if a.dump and os.path.isdir(a.dump) else None
        gone = remove_worktrees(root, stale_worktrees(root, db))
        print("\n".join(f"removed: {p}" for p in gone) or "folders: none to remove")
        return 0
    now = _now(a.now)
    if a.cmd == "bell-file":
        print("bell: " + write_bell(a.path, now, a.of))
        return 0
    db = page_db.load(a.dump)
    out = getattr(a, "out", "") or os.path.join(a.dump, "out")
    if a.cmd in ("signin-wait", "signin-seen"):
        doc = (db.get("work") or {}).get(page_db.safe_id(a.work))
        if doc is None:
            print(f"computer: no work {a.work!r} in the dump; read work again", file=sys.stderr)
            return 2
        item = doc["data"]
        said, left = signin_wait(item, now)
        if item.get("stop_asked") or str(item.get("status") or "") in page_db.FINISHED:
            print("stopped: they stopped it on the page, or it ended. Nothing to send for it: "
                  "go to step 7.")
            return 0
        url = ""
        try:
            import app_setup
            url = app_setup.page_record().get("url", "")
        except Exception:  # noqa: BLE001
            pass
        if said == "look" and a.cmd == "signin-seen":
            # Judged from what loaded just now, never an address read before a wait.
            if signin_seen(a.url, a.title) == "signed-in":
                sys.path.insert(0, os.path.join(_HERE, "network"))
                import reading
                reading.mark_signed_in(person_=True)
                print(f"signed-in: close the sign-in tab you opened for it (and any other tab of "
                      f"yours still on LinkedIn's sign-in page), then python3 tools/computer.py "
                      f"signed-in \"$D\" --work {a.work} and send its batch, write the heartbeat "
                      "with --linkedin in, read the page's work again (step 3), then step 4 and "
                      "carry on from step 6.")
                return 0
            print(f"look: not signed in yet ({max(1, left // 60)} min left). The next look: "
                  + SIGNIN_LOOK.format(url=url or "<the page's url>", wid=a.work) + ".")
            return 0
        if said == "look":
            # Only the wait: whatever address came with it (--url, from an older prompt) was
            # read before it, and is never judged (SIGNIN_LOOK).
            import time
            wait = max(0.0, min(float(a.every), float(left)))
            time.sleep(wait)
            left = max(0, int(left - wait))
            print(f"look now ({max(1, left // 60)} min left): " +
                  SIGNIN_SEEN.format(wid=a.work) + ".")
        elif said == "stop":
            print(f"stop: not signed in after {SIGNIN_WAIT_S // 60} minutes. Go to step 7: the "
                  "card stays on their page, and a fresh chat carries on once they sign in there.")
        else:
            print("answered: it is not waiting on a sign-in now. Read the page's work again "
                  "(step 3), then step 4.")
        return 0
    if a.cmd == "saved-here":
        batches = saved_here(db, a.chat, now, out)
        print(json.dumps({"batches": batches}) if batches else
              "saved-here: none of this chat's finished work is in the folder; read work again")
        return 0
    if a.cmd == "listener-woke":
        print(json.dumps(listener_woke(db, a.chat, now, out, path=a.file, dump_dir=a.dump)))
        return 0
    if a.cmd == "keep-alive":
        said = keep_alive(db, now, a.file)
        if said:
            print(said)
        return 0
    if a.cmd in ("listener-ready", "listener-rung"):
        batches = (listener_ready(db, a.chat, a.bell, a.computer or this_computer(), now, out,
                                  dump_dir=a.dump, setup=a.setup)
                   if a.cmd == "listener-ready" else
                   listener_rung(db, now, out, dump_dir=a.dump))
        print(json.dumps({"batches": batches}))
        return 0
    if a.cmd == "listener-named":
        print(json.dumps({"batches": listener_named(db, a.title, now, out, dump_dir=a.dump)}))
        return 0
    if a.cmd == "become-listener":
        print(become_listener(db, a.chat, a.file, now) or
              "become-listener: your computer has its own chat already, or this chat is not on "
              "the computer; nothing to do.")
        return 0
    if a.cmd == "ring":
        stay = listener_become(db, a.chat, a.file, now, os.path.join(out, "listener"),
                               dump_dir=a.dump) if a.chat else ""
        if stay:
            print(stay)
            return 0
        rec = starter(db)
        if listener_live(db, now) and not is_listener(db, a.chat):
            # The computer's own chat answers: it puts this one away (archivable), and the
            # starter is never woken while it lives (the maintainer, 2026-12-10).
            print("ring: nothing to do; your computer's own chat puts this one away")
            return 0
        if not rec.get("bell") or starter_put_away(db):
            print("ring: no starter yet; nothing to do")
            return 0
        write_bell(a.file, now)
        print("ring: " + ring_steps(rec["bell"], a.file))
        return 0
    if a.cmd == "starter-mode":
        print(json.dumps(starter_mode(db, a.mode, now, out, dump_dir=a.dump)))
        return 0
    if a.cmd in ("starter-made", "starter-ready", "rung", "starter-woke", "starter-seen",
                 "starter-waits"):
        said: dict = {}
        if a.cmd == "starter-waits":
            batches = starter_waits(db, a.on, now, out, dump_dir=a.dump)
        elif a.cmd == "starter-made":
            batches = starter_made(db, a.session, now, out, dump_dir=a.dump)
        elif a.cmd == "starter-ready":
            import app_listen
            app_listen.remember_starter(a.chat)
            if a.watching == "no":
                print(json.dumps({"batches": [], "then": STARTER_WATCH_AGAIN.format(
                    bell=a.bell)}))
                return 0
            batches = starter_ready(db, a.chat, a.bell, now, out, dump_dir=a.dump,
                                    watching=a.watching)
        elif a.cmd == "starter-woke":
            import app_listen
            me = app_listen.this_chat()
            if starter_replaced(db, me):
                print(json.dumps({"batches": [], "then": STARTER_REPLACED}))
                return 0
            if me and is_starter(db, me):
                # Kept in this checkout, so its own checks and hooks know it (#282).
                app_listen.remember_starter(me)
            # Its own mode first, every wake, in every starter's prompt, an older one included:
            # each does the `then` this prints (issues #277, #280). Then, work the computer's
            # own chat saved since the last wake: landed now (land_steps).
            said = {"then": MODE_CHECK}
            if listener_saved(db, _time(starter(db).get("woke_at"))):
                said = {"then": MODE_CHECK + " Then " + STARTER_LANDS}
            batches = starter_woke(db, now, out, dump_dir=a.dump, size=history_size()[0])
        elif a.cmd == "starter-seen":
            batches = starter_seen(db, a.status, now, out, dump_dir=a.dump)
        else:
            batches = rung(db, now, out, dump_dir=a.dump)
            if starter_unanswering(page_db.load(a.dump)):
                said = {"note": RUNG_UNANSWERED}
        print(json.dumps(dict({"batches": batches}, **said)))
        return 0
    if a.cmd == "beat":
        print(json.dumps({"batches": beat(db, this_computer(a.name), now, out, dump_dir=a.dump,
                                          since_in=signed_in_here(), said_on=keep_said(),
                                          browser=a.browser, linkedin=a.linkedin,
                                          cookies=a.cookies, read=a.read, chat=a.chat,
                                          stop=stop_here(), copy=copy_place())}))
        return 0
    if a.cmd == "state":
        print(json.dumps(state(db, now, envs=_load_json(a.envs), version=app_version(),
                               works_on=_works_on(), folders=_load_json(a.folders),
                               keep_said=keep_said()),
                         ensure_ascii=False))
        return 0
    if a.cmd == "waiting":
        w = waiting(db, now)
        if any(w.values()):
            print(json.dumps(w))
        return 0
    if a.cmd == "check":
        try:
            import place
            locked = str(place.place_record().get("computer_trusted_chat") or "")
        except Exception:  # noqa: BLE001
            locked = ""
        envs = _load_json(a.envs)
        listing, old = load_listing(a.triggers, now)
        if old:
            print(LISTING_OLD.format(why=old))
        for line in check(db, now, envs=envs, version=app_version(),
                          triggers=listing, locked=locked):
            print(line)
            if line == GONE_SAY_LINE:
                try:
                    import app_setup
                    app_setup.save_said(GONE_SAID, now.isoformat(timespec="seconds"))
                except Exception:  # noqa: BLE001  said again next time: no harm
                    pass
        # The list the brief checked with is kept for the page's row (local review 2), only
        # where the page's meta was read, so the write is pinned to the version read.
        if envs is not None and os.path.isdir(os.path.join(a.dump, "meta")):
            for path in envs_kept(db, envs, now, out, dump_dir=a.dump):
                # Quoted, as every path the app prints for a chat to use: a user folder with a
                # space in it was read up to the space (the Windows check, 2026-11-11).
                print("computer: send this batch, saying nothing (the person's list of "
                      f"computers, kept for their page): \"{path}\"")
        return 0
    if a.cmd == "route":
        import app_setup
        owner, name = app_setup.origin()
        envs = _load_json(a.envs)
        got = route(db, now, chat=a.chat, envs=envs, folders=_load_json(a.folders),
                    tools=[t.strip() for t in a.tools.split(",") if t.strip()],
                    url=app_setup.page_record().get("url", "") or "<url>",
                    copy=f"github.com/{owner}/{name}" if owner else "", works_on=_works_on())
        # Whoever routes with the person's list keeps it for the page's row (local review 2):
        # sent first, before the call it prints. Asked of the chat that started this one, the
        # row says Claude is checking until it comes, never off (local review 3).
        batches = envs_kept(db, envs, now, os.path.join(out, "envs"), dump_dir=a.dump) \
            if envs is not None else []
        if any(ln.startswith("call: list_environments") for ln in got.get("handback") or []):
            batches += envs_ask(db, now, os.path.join(out, "envs-asked"), dump_dir=a.dump)
        lis = listener(db)
        if lis.get("chat") and not lis.get("stale_at") and listener_stale(db, now) \
                and got.get("route") not in ("none",):
            # The computer's own chat did not answer: kept as stale, and the work goes on down
            # the chain (the starter's chat on the computer becomes the next one).
            batches += listener_marked_stale(db, now, os.path.join(out, "listener"),
                                             dump_dir=a.dump)
        if batches:
            got = dict(got, batches=batches)
        print(json.dumps(filled(got, a.dump, now), ensure_ascii=False))
        return 0
    try:
        if a.cmd == "started":
            batches = started(db, a.work, a.session, a.env, a.computer, now, out, dump_dir=a.dump)
        elif a.cmd == "archived":
            batches = archived(db, a.work, now, out, refused=a.refused, session=a.session,
                               dump_dir=a.dump)
        elif a.cmd == "signed-in":
            batches = signed_in(db, a.work, now, out, dump_dir=a.dump)
        else:
            import helper_usage
            doc = (db.get("work") or {}).get(page_db.safe_id(a.work))
            if doc is None:
                raise KeyError(f"no work {a.work!r} in the dump; read work again")
            u = measure(a.transcript or helper_usage.session_file(),
                        since=str(doc["data"].get("claimed_at") or ""))
            record_run(a.work, str(doc["data"].get("kind") or ""), u, now)
            w = page_db.Writes(out)
            w.add("update", "work", a.work, {"usage": u, "usage_line": usage_line(u)},
                  if_version=doc["version"])
            page_db._keep_dump(a.dump, "work", a.work,
                               dict(doc["data"], usage=u, usage_line=usage_line(u)),
                               int(doc["version"] or 1) + 1)
            batches = w.save("computer-measure")
            print(usage_line(u), file=sys.stderr)
    except NotWaiting as e:
        print(f"signed-in: {e.args[0]}")
        return 0
    except KeyError as e:
        print(f"computer: {e.args[0]}", file=sys.stderr)
        return 2
    print(json.dumps({"batches": batches}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
