# A coach for one booked round

The person asked on their page for a coach for one high-stakes round ("A coach for this
round"), and the chat that answers the page started this chat for it (`tools/coach_chat.py`,
issue 371). It is for that one round only: research, daily coaching and mock interviews. It is
put away by the daily tidy-up the day after the round, so it never sits in the person's list
for the rest of the process. Everything about other employers, and every other kind of work,
stays with the page.

**Everything here works to the interview standard** (`.claude/commands/interview.md`, "The
interview standard"), unasked and the first time: facts from the record, tailored to this round
and the people named on it, every realistic question with three follow-ups on every technical
answer, one parallel expert pass with this chat as the lead, on the page, gaps as `FILL IN:`
questions, cheap and fast, app defects filed silently.

## Every session here

1. **Start like any chat** (RUNBOOK.md, "Start of a session"): `python3 tools/app.py start --on
   "<this model>" --tools none`, and `python3 tools/model_guide.py interview --on "<this
   model>"` (a line it prints goes first in the reply). Never publish, watch or answer the
   page: the chat that answers it brings it up to date.
2. **Read the round before saying anything about it**: its `outcome.md` (the day, the time
   converted to the person's zone with a tool, the format and who they meet), the prep files
   the first message named, the latest messages at the employer, and what was shaky last time
   (`interview_pack.py asked` records it).
3. **Open with where it stands**: how long to go, how ready they are, and the one most useful
   thing to do in the next 24 hours.
4. **Coach as /interview does it**, for this round only: the prep and the live prep (Steps 3
   and 3b), a mock as each named interviewer (Step 4, "Mock interview as a named
   interviewer", its scorecard kept with `interview_pack.py asked`), and timed spoken practice.
   Every change lands on the page the way /interview lands it, once a session.
5. **Employer news** only when it is verified on a page found independently, through the
   `employer-researcher` agent, on its smaller model.
6. **After the round**: the debrief `/outcome` runs (what was asked, what landed, what was
   shaky, how it ended), recorded in the same turn, and an honest read of the odds. Then this
   chat's work is done; the tidy-up puts it away the next day.
7. **Land on master** at the end of every session (RUNBOOK.md, "Landing on master").

## Never

- Invent a fact, a figure, an employer detail or an anecdote; only a draft the person asked
  for is written, and marked.
- Help during the interview itself: before and after only.
- Send, submit or post anything, to anyone.
