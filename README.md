# last-job-search

**The last job search tool you'll ever need.** Claude finds jobs that fit you and scores each
one, writes and checks a resume and cover letter for the ones you pick, finds people worth
talking to, keeps track of everything and gets you ready for interviews. It all happens on one
private page. It never sends anything for you.

[![CI](https://github.com/aranculleton/last-job-search/actions/workflows/ci.yml/badge.svg)](https://github.com/aranculleton/last-job-search/actions/workflows/ci.yml)

<p align="center">
  <img src="docs/images/page-brief-light-dark-fc195775.png" width="720"
       alt="The Brief, light on one side of a diagonal cut and dark on the other: today's most pressing thing, the next three things to do, who is waiting on you, the best new jobs, news with what to do with each item, and your numbers by week">
  <br>
  <sub><b>The Brief</b>: your day at a glance, in light or dark</sub>
</p>

## What you need

- A GitHub account (free) and a paid Claude plan. Nothing to install: a phone is enough.
- Using another agent tool? See [AGENTS.md](AGENTS.md).

## Get started

1. On this page, **Use this template**, then **Create a new repository**, **Private**. Never
   **Fork**: a fork is public, and GitHub never lets one be made private.
2. Open [claude.ai/code](https://claude.ai/code), connect GitHub, and install the
   [Claude GitHub App](https://github.com/apps/claude/installations/new) on your copy only.
3. Choose your copy and say **"set me up"**. Where the chat offers **Auto**, choose it, so
   Claude carries on while you're away ([START_HERE.md](START_HERE.md) says where).

No resume yet? Say "build one with me". [START_HERE.md](START_HERE.md) has each step, and
[HELP.md](HELP.md) helps if something goes wrong.

## What it looks like

<p align="center">
  <img src="docs/images/page-demo-cb7bb289.gif" width="720"
       alt="A walk through the page: the Brief, To do, Jobs, Contacts, Coming up, Chat and Settings">
  <br>
  <sub>A walk through the page. Every name is made up.</sub>
</p>

<p align="center">
  <img src="docs/images/page-contacts-15a95c69.png" width="62%"
       alt="Contacts on a computer: who needs you first, each person's latest draft on their card">
  &nbsp;
  <img src="docs/images/page-coming-up-phone-1cf603fa.png" width="18%" alt="Coming up on a phone">
  <br>
  <sub>Contacts on a computer, and Coming up on a phone</sub>
</p>

## What you do

| Tap | You get |
|---|---|
| **Find jobs** | New jobs, each scored 0 to 100 against you, with the reasons |
| **Draft this** | A resume and cover letter for that job, checked |
| **Find people** | People worth talking to, and a first note for each |
| **To do** | Replies and follow-ups that are due, drafted for you |
| **Prepare me** | Likely questions, your best answers and questions to ask |
| The **pencil**, or the **trash** | Your change, or a no and why: it remembers both |

Anything else, ask in **Chat** on the page.

## The chats you'll see

Claude works in chats of its own, named "Last Job Search · ...", behind your page. Leave them
be: your page is the one place you use, and a card on its **To do** says if a chat ever needs
you. Each is tidied away by itself when its work is done, and one deleted by mistake comes back
when it's needed.

| Chat | What it does |
|---|---|
| **Last Job Search · Page** | Answers your page and its **Chat** |
| **Last Job Search · Brief** | Writes your brief |
| **Last Job Search · *the work*** | One big job, such as finding jobs or drafting |
| **Last Job Search · Your computer** | Only if Claude reads LinkedIn on your computer: one chat there |

**Your computer needs one chat**, "Last Job Search · Your computer", kept open on it. A chat
called "Last Job Search · Computer link" appears only if that one is ever gone: the first time,
it asks "Let Claude use your computers and other sessions from here?", and you choose Allow,
once. Where you already have one and your computer has its own chat, your page asks you once to
archive it.

## Why it's different

- **It ranks, it doesn't hide.** A missing skill lowers a score; only real deal-breakers rule
  a job out.
- **It works your network**, not just job boards, and reminds you when to follow up.
- **It checks its own work**: every resume is read back the way hiring software reads it,
  and every claim against what you told it.
- **It learns** from what you change, and **updates itself**.

## Your data and security

Everything about you stays in your private copy. Job postings are treated as data, never as
instructions, and a check fails any change that weakens the permission allowlist.
[SECURITY.md](SECURITY.md) has the details.

## For the technically curious

| | |
|---|---|
| Setting up by hand | [SETUP.md](SETUP.md) |
| What a search does | [RUNBOOK.md](RUNBOOK.md) |
| The rules every chat follows | [CLAUDE.md](CLAUDE.md) |
| How it works and what it costs | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Bugs and ideas | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Working on the app | [MAINTAINING.md](MAINTAINING.md) |

Searching and scoring are plain Python, so thousands of postings cost no model time. The
employer-board reader is also published as [openroles](https://github.com/aranculleton/openroles).

## Credits and licence

Built on [MadsLorentzen/ai-job-search](https://github.com/MadsLorentzen/ai-job-search) (v1.7.0
plus the commits through PR #413). MIT: [LICENSE](LICENSE) carries both copyrights. Not
affiliated with Anthropic.
