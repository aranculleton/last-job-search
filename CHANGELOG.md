# Changelog

> **Claude, if a sync just printed this line and nothing about profile upgrades:** this repo's
> `tools/sync_app.py` was older than the one it brought in, so it could not apply the app's
> improvements itself. Run
> `python3 tools/profile_upgrades.py --after-sync` now and do what it prints. From the next
> sync on, the sync does this by itself.

The app's history starts here. It began as a fork of
[MadsLorentzen/ai-job-search](https://github.com/MadsLorentzen/ai-job-search) at v1.7.0; that
project's history is archived, unmaintained, in [CHANGELOG-upstream.md](CHANGELOG-upstream.md).
Version numbers here are this app's own and do not track upstream's.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). An entry says what
changed and, where it matters, the failure that caused the change, because that is the part a
future session needs. `tools/sync_app.py` prints the lines a sync brings in, so write each one to
make sense to somebody whose repo just received it.

---

## [Unreleased]

### Fixed

- **Carry on finishes your setup once every answer is in.** Tapped on the page with all six
  answers given, Claude was told the page would ask the rest, so setup could sit stopped;
  it now finishes setup there and then (issues 405, 406).

## [4.22.2] - 2026-12-30

### Changed

- **A refresh of your page and your email drafts now come out right every time**
- **The steps the app gives for Claude's own screens were checked again.** Making a scheduled
  task in the Claude app now follows the screen as it is today, Chrome help names the other
  browsers it works with, and the words for Claude's memory match what it now does.

### Fixed

- **A page read saved by Claude's new page tools is read whatever the file is called.** The
  new tools save a read as a `.txt` file; copied in as told, it was ignored and a page
  refresh rewrote every screen as if the page were empty (issue 402).
- **An email draft never comes back run together on one line.** The upgrade that gave a
  draft its lines back said done, and the next morning's draft was written on one line
  again; every draft is now saved with its subject, greeting and sign-off on their own
  lines (issue 401).

## [4.22.1] - 2026-12-24

### Changed

- **Your page keeps working with the new tools Claude uses to read and save it**

### Fixed

- **Your page keeps working with Claude's new page tools.** Cloud chats (and the desktop app)
  now read and write the page's saved data with different tools, which save a read as one file
  of lines. The app reads those files directly with their versions, every chat is told the new
  tools when it starts, and each batch it prints is ready for the new write tool, so the brief
  no longer converts anything by hand (issue 396).

## [4.22.0] - 2026-12-20

### Changed

- **Saves no longer wake your chats, updates never get stuck halfway, and the brief's news is back**
- **Saving your work no longer wakes your page's chat, so saves cost nothing extra.** A save made in the background now moves your work in with a plain push wherever your copy allows it, with no pull request to open and merge, so your page's chat is no longer woken twice after every save.
- **A wake shows a step for your computer only when one is needed,** and says plainly which steps are required.
- **The full local check finishes sooner.** Its Python 3.9 test pass now runs in parallel.
- **`followup_drafts.offer_words` (tools/followup_drafts.py) and `page_db.stop_tapped` (tools/page_db.py) are retired.** Only tests called them. `salary_lookup.match_score` is gone too.
- **`tools/rehearse_sync.py --fresh` now rehearses copies made before 4.0.0** the way their own instructions said, so the oldest releases can be checked before an update goes out.

### Fixed

- **An update stopped halfway no longer stops every later update.** If a chat was closed while an update was coming in, the next check now takes it again whole instead of stopping every day. Anything you changed in the meantime is kept in `.set-aside/`.
- **The update check gives up on a connection that has stopped sending** after about a minute instead of ten, so a start, the brief or the page is never held up by a stalled network.
- **Once your own checks have run clean on the new version, they are no longer listed as waiting,** and chats no longer stop to start them again.
- **The morning brief's scheduled run no longer runs the day's update check twice.**
- **Your brief's news no longer comes back empty for small employers.** Every search round now includes news about your local job market, which has news every week, so one search round is enough. When it still finds nothing, only two quick searches are tried, never every search again.
- **A news story about several employers is no longer dropped because one of them is an employer you turned down.** Only news about that employer itself is left out.
- **Your page is brought up to date once each morning, after the news is final, not twice.**
- **A brief chat that can no longer start a fresh one stops trying every morning.** The next chat you open moves your brief into a fresh chat, so it stays quick and cheap (Profile upgrade: `brief-out-of-a-deep-chat`).
- **The instructions now say the brief runs in its own chat, "Last Job Search · Brief",** and which chats the app makes for itself.
- **The daily tidy-up never overwrites your morning brief's instructions from a shortened list of scheduled tasks.**
- **The computer checks never act on an old list of scheduled tasks.** An old list is said to be out of date and read again.
- **A question about manners or about your search is no longer taken as a reaction to a draft.** "Is it rude to follow up twice?" or "how do I make it more likely they reply?" no longer stops the chat to ask about it.
- **A long chat that answers your page no longer reads the whole page again when nothing on it has changed** and no fresh helper can take over yet.
- **Answering your page no longer leaves its cost log unsaved,** which held the end of each turn for a save that was already under way.
- **An application whose checks could not run is no longer shown as checked and clean.** It says one of its checks could not run.
- **If a document fails to compile partway through a batch, the documents already fitted keep their changes.**
- **A broken do-not-target list no longer quietly lets every employer on it back into your search.** The search stops and names the file.
- **A job you set aside yourself stays set aside when a later search rules on it too.**
- **A problem reading the people you know at an employer is now said,** and a job at an employer that interviewed you before still gets its lift.
- **New Zealand's Matariki holiday is now skipped when follow-ups count working days** (2022 to 2035). For Australia only the national holidays are counted: add your state's own in your search settings.
- **An email put on a contact's card keeps its subject and its lines.** One that arrives run together on one line is refused, and emails already on a card that way get their subject, greeting and sign-off back on their own lines (Profile upgrade: `email-drafts-lines`).
- **Drafting a reply no longer accepts an empty message from them,** so a blank message can never reach a contact's history. A draft already written goes on their card in one step.
- **An interview pack has its title once and one of each section.** A section written under another name ("Who you're meeting", "The day") or written twice is folded into the pack's own, and packs already made are made again this way.
- **An interview pack's one screen never lists a story still to be written,** and a question that a newer decision in the interview record settles leads with that decision.
- **Phone numbers reserved for TV and film are no longer reported as a leak of the public app:** all of Ofcom's drama ranges and US 555-01xx.
- **`python3 tools/app_watch.py --all` stops at a time limit** and carries on where it stopped when run again, instead of being cut off with nothing said.

## [4.21.0] - 2026-12-16

### Changed

- **Your computer needs one chat now, and fixes for the computer's chats and your own checks**
- **Your computer now needs one chat, "Last Job Search · Your computer", not two.** The chat you set your computer up in stays open as it, and after each job it saves your work without waking any other chat: your next save in the cloud (your page, the brief, the daily tidy-up) brings it in. "Last Job Search · Computer link" is made only if your computer's own chat is ever gone. If you have one already and your computer has its own chat, your page asks you once to archive it, with the steps; nothing stops working when you do. No profile upgrade: the card comes by itself, once.
- **The computer's own chat renames itself to "Last Job Search · Your computer" even where an earlier try failed.** It was asked once, and a chat made before the name changed kept "Job search: on your computer" for good. It is now asked again, at most once a day, until it says the new name took (three tries at most).
- **Your page no longer says your computer was "not seen" while its own chat is at work there.** Each wake of that chat, and each line it shows on your page, now counts as your computer being on, and a computer with no check-in yet gets one.
- Steps for the Claude app's screens follow its current help pages: the app's browser menu, a cloud chat's settings (now the ⋯ menu after its title, then Edit environment), where Auto is chosen, the Remote Control setting on your computer, and installing the plugin.
- **A "Computer link" chat whose bell was never confirmed is no longer rung for nothing.** Recorded as ready before its watch was confirmed, it was rung, unanswered, until two rings and two looks had gone by; now it is rung once, kept if it answers, and looked at and made again only if it does not. One that was never rung is no longer replaced unasked, so it costs you no new Allow and no card to archive the old one.

### Fixed

- After an update, the step that brings your own checks in line no longer says it is finished before your checks have run on the new version: it said so while two of them still failed (#392).
- Your own checks no longer run twice at once when they take a long time: the second run waited only 15 minutes before taking the first as stopped.

## [4.20.0] - 2026-12-10

### Changed

- **Drafts, your brief, your interview page and the chats on your computer now do what you would expect, and cost less**
- **Your morning brief costs about a third of what it did.** Its chat now starts fresh every two days, as the brief's first step, and it runs at medium effort, which is all a brief needs. One brief chat had grown to about $2.60 a morning.
- **You can choose what a first note leads with**: who you are, or what you share with them (`NOTE_ORDER` in your networking settings; unset, nothing changes).
- **A shorter README.** "The chats you'll see" is now a few lines and a four-row table instead of a wall of text.
- **The app maintainer's builder is one chat, named like the app's other chats**: "Last Job Search · Builder". Its weekly release and its daily check for reported bugs both run there.
- **`interview_round.brief_lines` is retired.** The brief reads each round with its readiness from `interview_round.brief_rounds`, whose `line` is the same words.

### Fixed

- **Old brief chats are put away.** When the brief moves to a fresh chat, its next run archives the one it left, so your list no longer fills with "Last Job Search · Brief" chats.
- **No more false "your brief didn't come".** It was raised while the morning's brief was still running, and every morning for anyone well east of UTC (Australia, Japan).
- **Your page's updates are no longer refused.** Its version numbers are kept after every read again, and a refused update is tried again next time instead of being recorded as done.
- **An improvement that cannot be applied to your copy is no longer offered every morning.** It can be put aside until the app changes it again.
- **Your reactions to a draft are caught, however short.** "Slightly more polite?", "No exclamation mark", "make it shorter", "not like that" and "That's very blunt" were missed, so the same message was drafted again and again before anything was learned.
- **Drafts start closer to right.** A message you approved is no longer copied once you have banned its words, and the length a message must keep to is said before it is drafted, so a note no longer takes four tries to come in under 300 characters.
- **A reply you ask for is drafted even at an employer you turned down**, such as one putting a recruiter's call off. That bar only stops the app offering messages there.
- **The chat that answers your page is replaced once it grows long, even when you write in it directly.** One ran for nine days.
- **Your brief says more of what you need to know**: a round within a week that is not ready comes first in Next three, the applications it closes as "no reply" after 45 days are counted, you are told once a week when Claude cannot start on your computer, and the news is there more often.
- **Your interview page shows the round's address, entrance, floor and who it is with**, however the record writes them, and a prep you wrote by hand is never rebuilt over.
- **Your owed list tells the truth.** A draft the conversation has moved past, or still saying "Hi [name]", is never "ready"; an interview invitation is never a request for your resume, and "I can't refer you" never an offer; a follow-up pointing at times from weeks ago is refused; a hold on a contact holds their follow-up; and every line says what to do.
- **"No more messages to them" holds**, even after a message to them is logged later; only you reopening them lifts it. A reply to someone you set aside is owed again.
- **A LinkedIn download no longer brings back someone you closed as a second row**, and the old duplicates are joined.
- **One count of connection requests to withdraw**, everywhere, said truly ("they have waited 3 to 27 weeks"), and never shown as months overdue.
- **The visa sponsorship answer reads every way of saying no.** "No sponsorship is required" was answered Yes.
- **A live posting is no longer marked closed** because its board's address changed, and a page the site will not show is "unknown", never "closed".
- **Your applications keep what is yours**: answers you add to a form survive the answers being written again, pay is never matched to an unrelated employer sharing a word like "Bank", and a letter is dated on your own day.
- **People and notes are read right.** Someone who moved on is not kept at their old employer because their headline mentions it, notes count characters as LinkedIn does, and the voice check reads curly apostrophes and your own opening line.
- **Your page keeps every screen current and stays quick on a phone**: a read that came back in parts is read to the end, a screen no longer used is taken off, old finished work and old chat records are cleared a little at a time, and the Jobs summary agrees with its rows.
- **A To do card never sends you to a chat that is gone.**
- **The "report a problem" link is checked for anything of yours** (a contact, an employer, an email or a phone number) before it is ever shown, and phone numbers written without a "+" are caught too.
- **Saving never waits on another chat.** A job's chat never messages another to save its work (work not saved after half an hour is said on its card, with Try again), and scheduled runs save in the background without waking themselves.
- **The chats on your computer cost far less.** The one that starts them no longer wakes every ten minutes while it waits for your Allow, the computer's chats are replaced once they grow long, and a wake reads only the work meant for the computer.
- **Your page knows your computer is on while a chat there is in use**, and says so plainly when it is not answering.
- **The daily tidy-up of old chats works on an account with many chats.**
- **Practice is helped with in full.** A past or practice test, and a mock interview you booked, are prep; only a live interview is never helped with while it runs.
- Smaller fixes: your brief's time is said as you set it; everyday upkeep no longer shows as daily "improvements"; a branch already saved is never called unsaved; "cover letter" is understood everywhere a letter is; a general resume's checks are kept beside it; an interviewer named with their role in brackets keeps the bracket; a finished item's summary is asked for at its 15 words; your own failing checks are named once, by the name that runs them; a changed quiet period is read at once; no false profile mismatch for a code file named beside where your facts come from; `--reason` works for "not now"; the private-details check of the public app finishes again, about four times faster.

## [4.19.1] - 2026-12-04

### Changed

- **A page updated many times can take updates again**

### Fixed

- **Your page keeps taking updates, however many it has had.** Each update left the page's old code files on it, so a page republished about 90 times reached the most files a page may hold and every update after that was refused. Claude now keeps count, checks the page's own list of files before it fills up, and takes the old ones off first; a page that is already full is cleared the next time it updates, with nothing for you to do (issue 379).

## [4.19.0] - 2026-12-03

### Changed

- **Interview help to one standard, a coach for a round, one-step withdrawal, and problems reported with no permission asked**
- **Interview help works to one standard for everyone, without being asked.** It reads the interview's record first (the day and time from the invite, in your own time zone), prepares for this employer, this round and the people you will meet, covers every realistic question from basic to deep with at least three follow-ups on technical answers, checks its work with a coach and the interviewers played back to it, puts everything on your page, and asks you a short question where something is not known instead of making it up (issue 371).
- **Ask a question, get an answer.** When you ask Claude a question, it answers it and stops; it no longer starts changing things or drafting because the answer points that way. It offers the next step in one line, and does it when you say so (issue 371).
- **Recording spoken answers stays with your phone.** For timed practice, record yourself with your phone's own voice notes and paste the transcript: Claude checks it for filler, hedging and answers that ran long. The page itself never uses your microphone, and nothing is recorded by the app (issue 367).

### New

- **Withdrawing from a process is one step.** Say you are pulling out of a job and Claude records it everywhere at once: the application is marked withdrawn, its record dated, and the recruiter and anyone else who was part of it are left with nothing to chase, so no follow-up comes due. (issue 371)
- **An interview's time shows on both clocks.** Where an interview is booked on another zone's clock, your page shows its time in yours with the employer's beside it ("14:00 London time (09:00 Toronto time)"), and Claude reads the time from your record every time it tells you when a round is, never from memory. (issue 371)
- **A coach for one interview round.** On a round that is booked, ask for A coach for this round and Claude sets up a conversation just for it: research, daily coaching and mock interviews as the people you will meet. It is put away by itself the day after the interview, once the debrief is done, so it never stays for the rest of the process. One at a time (issue 371).
- **Your part on the project now shows on a round's screen.** It walks through how that kind of employer's projects usually run, step by step, and marks the steps your own experience shows you doing, so you can say where you would come in. Nothing is guessed: a step your profile does not show is left unmarked (issue 367).
- **A short debrief after every interview round.** Claude asks how long it ran, who asked what, what landed, what was shaky and how it ended, keeps it in one step, gives an honest read of your chances, and builds the next round's prep starting from what did not land (issue 371).
- **A change to your interview prep reaches your page in one step**, with no extra page reads, and says whether the read-aloud version still matches it (issue 371).

### Fixed

- **Chats on your page never ask for permission to report a problem with the app.** In the app maker's own copy, each new page chat asked for permission to report, and a chat started to get it had none either. Now a chat only notes the problem in your copy and carries on, and the app's builder reports it from there within half a day (issue 371).
- **Thank-you notes and withdrawal emails come out short.** A thank-you after an interview is held to two or three lines, and a withdrawal or apology to one short apology, with no blaming yourself and no detail. A length or rule you have given Claude for these still wins. (issue 371)
- **Help about Claude's own screens matches Anthropic's pages again.** Eight statements are brought up to date: where your pages are kept (claude.ai/artifacts as well), when Claude stops answering a flood of comments on a page, the permission setting on a phone, scheduled tasks made from a chat on the computer, and the wording behind connecting GitHub and cloud network access. Your copy takes the new words with its next update.
- **An interview prep rewritten by hand is never damaged by a rebuild.** Rebuilt over a prep a chat had rewritten, the title and "What they are assessing" came out twice and real likely questions gave way to empty ones; such a prep is now kept whole, as one written from scratch is.
- **An in-person case study is prepared as a case worked in the room**, not as homework presented back, and an answer about why you changed jobs is never offered for "What did you leave out, and why?".
- **The pay in your read-aloud prep is what the employer said or your own band.** A range neither the recruiter nor your profile had given was refused; the range they stated is now on the prep, with where it came from (issue 369).
- **A prep you or Claude wrote by hand is checked against the interview's record**: a round it says was held that the record lacks, an interviewer it leaves out, a pay figure nobody said. Your page says plainly when such a prep has no read-aloud version yet (issue 369).
- **A time with no time zone for an interview in another city is asked about**, never read as your own time: one was five hours out. A zone word nobody can place is treated the same way everywhere (issue 369).
- **The interview record is read in date order**, whatever order its notes were written in, a note that something was still to arrange retires once it is arranged, and every model or method on the resume you sent gets a follow-up question in your read-aloud prep (issue 369).

## [4.18.0] - 2026-11-25

### Changed

- **Interview prep now has a screen for each round with flashcards, a plan for the day in person, stories, numbers and a readiness score**
- **Read your prep opens your interview prep in a place of its own.** On an employer's card, an interview's card, To do, Coming up or the Brief, it opens the prep full screen, starting on the one-screen summary with each likely question one tap away and a bar at the top that goes straight to each part; the cards link to it instead of holding it at their foot, and a follow-up's own follow-ups show under it. Your page gets it by itself with its next update (issue 365).
- **The app's builder hands over to its next chat by itself.** After each release, and after each weekly run, the chat that built it starts the next one, moves its scheduled tasks there and puts itself away, so the maintainer never pastes a prompt. Nothing in your own copy changes.

### Added

- **Your interview has a screen of its own that gets you ready.** Read your prep now opens on the round: how long to go, where and who, today's step of your plan, how ready you are in a sentence with the one thing to do next, then who you meet and what each is likely to ask about, the format and your cheat sheet, before the questions (issue 367).
- **An interview in person comes with a plan for the day.** Getting there, what to bring and wear, the day's times, the last five minutes and the whiteboard, with anything not known yet said so, and Confirm the plan asks Claude to check it and fill in what is missing (issue 367).
- **Practise with flashcards.** Practise shows each likely question, then its trigger word, points and follow-ups once you have said your answer, with a 90-second clock you start yourself; mark it Got it, Shaky or Missed and it comes back in 1, 3, 7 or 14 days, missed cards first. Filter the cards by part or by who is likely to ask (issue 367).
- **Your stories against the questions they answer.** Each story is a card with its trigger word, and a grid shows which question is its home and where it is a backup; on a phone it is a list a story (issue 367).
- **A numbers card with a drill.** Every number you may want to say, with what it is; Drill hides them so you can say each before you show it (issue 367).
- **Cases to work through out loud, where you sit on the project, and a plan to the day.** Each case has its steps, its numbers drawn as bars and its picture, and Done keeps that you worked through it; Mock interview with Claude plays the person you meet. The project's steps mark the ones you lead, and the plan marks today (issue 367).
- **Practice cases for a case round.** Claude picks cases that fit the kind of employer (operations: a bottleneck, capacity, how busy a fleet is, a backlog; data: a metric that fell, an A/B test, a forecast that missed; finance; and general ones like market sizing), each worked out loud with the numbers said as you go and a small sketch to draw (issue 367).
- **A mock interview with the person you will meet.** Ask for a mock, or press Practise with Claude, and Claude plays that interviewer: one question at a time, follow-ups at least three deep on technical answers, no praise until the end, then a short scorecard (got it, shaky or missed for each question, and the two things to practise next) that the prep for your next round starts from (issue 367).
- **Timed practice out loud.** 90 seconds an answer; paste what you said, from your phone's voice notes for example, and Claude points out filler, hedging and answers that ran long, using your own rules. Nothing is recorded by the app (issue 367).
- **Claude reads everything you asked, and checks its answer, before it replies.** For any request bigger than a quick question, a small helper first reads every message you sent on the task, not just the last, and lists what you want; the experts you ask for are really run; and a second helper checks the answer against that list, sending it back to be fixed if anything is missing, generic or not on your page. Your copy gets both with its next update (issue 370).

### Added

- **Practise each interview round with answer cards that come back when you need them.** Every likely question is a card with what to say, from your own answers and stories; mark it got, shaky or missed, and it comes back after 1, 3, 7 or 14 days. Your page gets it by itself with its next update (issue 367).
- **A one-screen cheat sheet, your stories and every number from your profile, for each round.** Who you are meeting and what each is likely to dig into, six to eight stories with where each comes from in your profile, and the numbers to drill until you can say them without looking (issue 367).
- **Technical answers are prepared three follow-ups deep.** The third asks about the model or method your profile records for the work; where it records none, the prep asks you which it was instead of guessing (issue 367).
- **An interview in person gets an "On the day" plan.** Where to go, when to arrive, what to bring and wear, a whiteboard or paper case, the day in order with time zones, the last five minutes and the debrief after; what only you know is asked once and kept (issue 367).
- **How ready you are, round by round.** Your page and the morning brief say how ready you are for each interview still to come and the one most useful thing to do next, and the next round's prep starts from the answers you were shaky on (issue 367).

### Fixed

- **A table in your interview prep reads as a table.** A prep holding a table showed its raw lines of pipes on your page; it is now a table, and on a phone each row is stacked with every cell under its column's name (issue 368).
- **A live interview prep that no longer passes its checks is not shown as ready.** It is checked again whenever its checks change, and the prep itself is shown until it is fixed (issue 369).
- **An interview you withdrew from, or that ended, ends on your page even if the tracker was not updated.** What outcome.md says now wins, and Claude puts the tracker right (issue 369).
- **A stock answer marked as not for an employer is never offered for it.** Where none fits, Claude asks you first, and your notice period is never taken from one (issue 369).
- **Two long job titles at one employer no longer share one folder.** The second gets a folder of its own, and the first keeps its name (issue 369).
- **A round you ticked as done keeps its day, who it was with and how long it ran** when written "done", "held" or "had" (issue 369).
- **A note in your interview checklist is no longer read as a round**, and a round written on two lines counts once (issue 369).
- **The steps to show the app's browser name where its button is now**: at the top of the chat, or in the ⋮ menu beside those buttons when it has none (issue 373).
- **A moved interview, or a new interviewer or length, takes the old live prep off your page** until it is made again for the round as it now is (issue 369).
- **A sentence cut short in your prep keeps its "..."** instead of reading as if it were whole (issue 369).
- **A posting's level heading or years of experience are asked as an interviewer would ask them**, as "Walk me through your experience in ..." (issue 369).
- **An interview time with a zone the app cannot place (such as "IST") is no longer read as your own time.** Claude asks for the zone's full name instead (issue 369).
- **Deeper interview prep reaches your page.** A question a chat adds to your prep, and the follow-ups written under it, now show on your page with the rest, and the follow-ups are no longer read as part of the answer above them. Technical questions in a prep now come with the follow-ups an interviewer digs into, two deep, and a modelling answer is prepared from the model and method your profile records rather than the language it was written in (issue 362).
- **A corrected interview answer is never hidden behind an older live prep.** When an answer in your prep changes after the live interview screen was made, your page shows the prep as corrected until the live screen is made again from it, and the chat is told to do that. Technical questions on the live screen now go four or five follow-ups deep, as a technical interviewer does, and a modelling answer must name the model your profile records (issue 363).
- **An interview prep is for the next round, and stays short.** Built for a new round, it leaves out the answers you wrote only for the round already held (kept apart, never lost, and Claude brings any back you ask for), puts first the questions you found hard last time, and is not ready while it is longer than a prep should be. Booking the next round now reminds the chat to record what was hard and build the prep for that round only (issue 364).
- **An email reply you logged as sent no longer teaches a false rule.** Its draft's "Subject:" line was read as words you cut, and every later email draft would have lost its subject; a rule already learned that way is no longer followed (issue 357).
- **A save in the background no longer wakes your chat.** Each one left the chat following its save on GitHub, with nothing for you; the chat now stops that at once (issue 359).
- **The tour shows you round the page as it is now.** Its Contacts step sent you to "Messages", a view the new look took away: each person's note waits on their card. And its To do step said the trash puts a card away, where a card is put off with Later.
- **A page update made again before the first was sent keeps every change.** Your page could miss most of an update, and the rest could be turned away, when Claude rebuilt it before sending: the first, never sent, was taken as already on your page. Now only an update seen to arrive counts (issue 358).

## [4.17.0] - 2026-11-19

### Changed

- **Your page has a new look with smaller text and simple icons, and every employer has a card of its own**
- **Each of your own job sites gets the time its jobs have earned.** Every job site of your own that asks to be sent questions slowly was given the same minute after LinkedIn and freehire, whether its jobs had often reached your list or never once had. Now each search remembers how many of a site's jobs reached your list scoring 60 or more, over its last five searches: a site that finds them goes on longer, up to its full 20 minutes; one that has found none in its last three searches is tried for its first minute only, so a site that starts finding them is still noticed; a new site keeps the minute it had. A time you set for a site yourself stands, and every search says each site's time and why (issue 327)
- **One strong reason to want a job is no longer outweighed by many small ones.** When several of the things that lift a job for you appeared in one posting, each added its full points, so a job that named five things you know a little, six points each, ranked above one that was squarely the work you want, at twenty. Now the strongest counts in full, the next at half, the next at a quarter and so on, still 30 at most, while a penalty you set still counts in full; the explanation of a job's score says what each one counted, and the jobs already on your page are scored again by themselves (Profile upgrade: `jobs-rescored`) (issue 327)
- **What you want from a search is kept in one record, in your own words.** The employers you turned down, the kinds of employer you ruled out and the employers you want ranked up were each kept in a different setting, so one "no" had to be copied into several by hand. Now each is kept once in your profile's record of what you want, with your words, the day you said it and whether it rules jobs out or only ranks them; the employer check, the ranking, the searches by name and the employers' own job sites all follow it, and a chat adds to it with one command. Your settings from before move into it by themselves, each deciding exactly what it did before (Profile upgrade: `wants-moved`). A sector you ruled out with a written pattern stays where it is: which kind of employer it means needs a chat (issue 327)
- **Where you search, your pay floor, and the signs of work-life balance and kinds of role you weigh are kept in the same record, in your words.** They stay the settings the search reads, and your record of what you want now keeps each beside them with your words and the day: a chat changes a place or your pay with one command that writes both, a change you make on your page is kept there too, and a setting changed by hand since is pointed out for a chat to put right rather than guessed. A sign of work-life balance or a kind of role that ranks jobs keeps its own reason as its words, and one with no reason waits for a chat to ask you, never made up. A "no" to an employer or a kind of employer can now be said to only rank their jobs down instead of leaving them out, when you say so; every "no" you gave before still leaves them out, and the explanation of a job's score says when one ranked it down. Your rules says which ruled-out sectors are still kept as words to look for rather than as a kind of employer. What you have now is kept in the record by itself, with no setting changed (Profile upgrade: `wants-seeded`) (issue 327)
- **Employers nobody has judged are judged inside the search, before you see the list.** A search ranked employers that none of your lists name below the ones they do, and left them for a chat to judge afterwards, if at all, so the list it reported was not the list that clears your bar. Now the search writes a short brief, a small, quick helper judges each employer from it against your bar of pay, prestige or signal, and the search cuts again with those judgements before it reports. Each is kept for good, marked as the search's own, so you or a chat can overturn it; the search waits for the helper three minutes at most, and an employer it did not judge still waits below judged ones (issue 327)
- **`computer.listener_quiet` is retired.** It told the old keep-alive ring when the computer's own chat had gone quiet; the chat now waits for work in code and nothing rings it to keep it awake, so nothing used it (issue 322).

- **Your page has a new look, and it is quicker to use.** Warm paper and charcoal with a clay mark, one clear type scale, and one kind of each control: buttons, tabs, search, filters and folds look and behave the same everywhere. On a phone, Coming up has its own tab and Chat is a button at the top, as on a computer. Each card shows one main button, one other and More, so what to do next stands out; To do and the Brief give the same answer to "what next?", with a call or test booked today leading the Brief. Jobs are grouped by how far along they are, best match first, each with one fit ring; Coming up is one card a day; Contacts puts Copy and I sent it under each message, and the cards for an employer, a person, an application and an interview share one tidy layout, with an Update menu and where things stand as steps. An employer's card now also says what Claude found about them and whether they clear your bar. It is easier to read with a screen reader or high-contrast colours too.
- **The page's text is a step smaller, and simple things are simple icons.** On a computer the text is 14px, the size Claude's own app uses, and Larger and Smaller are small steps either side of it. Each of a draft's documents has its own download icon in place of "Get both files", and a copy, an edit or a removal that only does that is its icon. "I have applied" stays on a card that asks you a question, and the Brief's Coming up lists everything booked.
- **The cards that open from a name are cleaner and easier to read.** An employer's, a person's, an application's and an interview's card now list what they hold as tidy rows: each says where it stands and opens with one tap, the arrow at its end saying so. An application's and an interview's stages run down a timeline, filled once done. On a laptop a card is as tall as what it holds, and its title no longer has a box drawn round it.

### Added

- **Every employer has a card of its own.** Tap an employer's name on a job, an application, a person's card or an interview: its card shows your roles there with where each stands, the people you know there and your interviews, and each opens its own card. The same employer is found however its name is written.

### Fixed

- **A link to Applied opens Applied.** It opened whichever Jobs tab you used last.
- **Jobs' numbers add up and agree.** "5 to apply for" stood over parts adding to 4: a job asking whether you applied is no longer in the total, only in its own count, and the Brief now says the same number as Jobs, as "2 to say if you applied".
- **A job being written that has a question for you is under Needs your answer**, not Being written, and counted there.
- **Your CV is shown once on Jobs.** To apply had a link and a card for it; the link stays on every Jobs tab and opens its card on Your profile.
- **"Finding jobs" is said once while a search runs.** A pill of it beside the work button and the open panel did nothing when tapped; the work button and the search's own card say it. The same for Find people on Contacts.
- **Settings names what it counts: "Kinds of job you hid"**, beside Jobs' count of single jobs you hid.
- **A CV made for someone has its trash too**, asking "Not sending this to Tamsin?", with the file kept.
- **The tour describes Jobs as it is now**, To apply and Applied, in your word for the document.
- **On a wide screen a document's download and pencil, and Stop Claude on a card, sit near their words.** On a very wide screen they stood across the card, about 1,000px from what they act on.
- **On a phone the line under each past job in Your profile is shown in full.** It was cut short ("4 poi..."), though it is what the row is for.
- **Your profile on a wide screen reads what to fill in, then your experience, then the rest.** Education stood beside "Still to fill in", so it read before your jobs.
- **Contacts in the side menu shows how many messages you have to send**, as Jobs and Coming up show theirs.
- **Settings says "Only in the Claude app" beside reading LinkedIn profiles**, where "Open in the Claude app" read as something to do.
- **On a phone "End of day" stays on one line in Coming up, and a name on a To do list gets all the room its buttons leave.**
- **On a phone "I heard back" lines up with the card's words when it sits under "Prepare me" and its time**, where it stood further in than under a lone button.
- **No more holes between words on the Brief.** "Have   you used Looker?" and "Juno,   Wren and 5 more" had a wide gap mid-line where a line broke near a dot. The words now sit a space apart.
- **Coming up lets you read the next interview's prep.** Its row said "Prep ready" with no way to open it; it now has "Read your prep", as the Brief does.
- **A job waiting for Claude reads as waiting.** Its title stays beside its dot, with "Waiting for Claude" under it, no empty bar until Claude starts it, no line saying it runs in a chat of its own while it waits, and "Waiting:" over a single job. It says "Claude starts this next" rather than talking about a helper.
- **The time on a running job starts with a capital letter** ("Under a minute so far · about 7 min left"), and the time left never splits over two lines.
- **The work button at the top of a phone says what its number is**, such as "2 busy", never a spinner and a bare "2".
- **Today's interview on the Brief is a box its own size**, never stretched to twice its height on a wide screen.
- **Messages to send names one employer one way.** "Larkspur Retail" and "Larkspur Retail Ltd" showed as if they were two employers.
- **A To do card about a person is put off the same way as every other card.** "Send Tamsin your CV" had a trash in its corner, which asked "Not Tamsin?" about the person who referred you; it now has the clock and "Later", and "Not Tamsin?" is under its More.
- **The Brief's tip about your prep names its button in quotation marks**, and each line on the "Help Claude do more" card ends with a full stop.
- **An interview you withdrew from, or one that has otherwise ended, is now with your finished interviews in Coming up.** It sat among the ones still to come, still offering "I heard back" and your prep; now it waits under "earlier, finished" with the others, and its card offers nothing more to do.
- **Contacts uses the whole width of a wide screen.** On a big window each person's card ran the whole width with its message kept to a comfortable line length, so the right half of every card was empty. Where there is room, the cards now stand side by side, in the same order, and a phone or a smaller window keeps one under the other.
- **A change made by hand to one of the app's own files on your computer no longer stops every update.** Only a chat in the cloud could get past an unsaved change like that, so a copy on your computer with one never updated again. The update puts the app's own files back in any case, so your change is now kept in a folder called .set-aside, where nothing of it is lost, the app's file is put back and the update comes in, saying so once. Unsaved changes to your own files still wait for you, as before.
- **A file of your own with the same name as one an update brings no longer stops every update.** On your computer nothing ever moved such a file out of the way, so the update stopped on it every day. It is now kept in the .set-aside folder, nothing of it lost, the app's own file takes its name and the update comes in, saying so once.
- **The chat that looks after your page follows the newest instructions as soon as an update brings them.** The update's note to read them again reached only the helper doing the work for it, so a chat kept open for days went on following the instructions it started with. That note now comes back to the chat itself.
- **The daily tidy-up never puts away a chat it should keep.** A chat you started yourself whose title began like the page chat's (such as "Job search page not updating") could be put away as an old page chat; the brief's own chat could be put away while the brief was off; and an older page chat used after its last save could go before that work was saved. Each is kept now. A chat the tidy-up meant to put away but could not is tried again rather than left for good, the very old "Job search ops" chat goes once nothing uses it, and the chat on your computer renames itself there, once, since a rename from Claude's side never showed in your computer's list.
- **Old chats are tidied away every day again.** The chat that looks after your page starts afresh each morning, and on those days it only ever checked the one chat it had taken over from, so the day's tidy-up never ran: old page chats, the brief's old chats and chats still under their old names stayed in your list. The day's tidy-up now runs first on every day, the chat taken over from included, and the chats left over since are put away and renamed at your page's next check-in (issue 347).
- **Old chats are tidied away even on a quiet day.** Only the chat that looks after your page tidied, and only when you used your page, so a quiet page, or one looked after by a chat on your computer, was never tidied. Your morning brief now does the day's tidy-up whenever nothing has done it yet that day, and never puts away the chat that looks after your page or its own.
- **A job site that asks for a pause between requests always gets its full pause.** A search waited the pause from the moment it gave a request its turn, and the request went a little later, so when one request was slow to set off the next could reach the site sooner than it asked. The pause now runs from when each request really goes.
- **The page builds faster for a big contact book.** With thousands of contacts and messages, bringing your page up to date asked the same questions of the same people again and again: who was waiting at each employer was counted from the whole contact book twice for every new person checked, and each conversation's count of messages, each person's place and each employer's standing were worked out afresh for every list that showed them. Each is now worked out once each time the page is built, and a big search's page builds in about three quarters of the time, with exactly the same page (issue 336).
- **To do, Contacts and Messages judge who you may write to on the same day.** Whether someone is held back by a rule that counts days, such as your quiet days after writing to them, was read on the page's own day for Contacts but on the computer's day for To do and Messages. So on a page made for another day, or one brought up to date just as midnight passed, one person could show as held back on Contacts while To do offered a follow-up to them and Messages offered the note drafted to them. All three now read the page's own day, and so does the check of a message you wrote yourself (issue 341).
- **A reply you ask for while others wait in line says it is waiting its turn, not "Next".** Pasting several replies in a row, the card of the last one said "Next" until its work reached the page, then "Waiting its turn". A reply joins the end of the line once Claude takes your tap, so its card now counts what waits ahead of it from the start.
- **A search run again soon after reuses what it was just answered, whatever your computer's clock says.** A search kept what each site answered for a few hours, so running it again asked nothing twice; but on a computer whose clock stood apart from its files' dates, every kept answer looked old and was thrown away as soon as it was kept, and the second search asked everything again. Each kept answer's age is now read on the clock that dated it.
- **An employer you turn down is turned down everywhere at once, and a whole kind of employer can be too.** Saying no to an employer meant changing several of your settings by hand, and one missed kept working against you: employers you had turned down were still ranked up, searched for by name and read from their own job sites, so a search spent its questions on jobs it then threw away. Now one step does all of it, whether you say it on your page or in a chat: the employer is left out, taken off what ranks it up or searches for it, and noted with your words and the day in your summary. "No pension funds" is now one rule on what an employer is, not a list of names. Every search says first what it is searching with (how recent, where, what is out, what changed since the last search), asks nothing of what you turned down, and names any setting still at odds with it; anything already at odds is put right by itself (Profile upgrade: `declined-tidied`), and a search run on its own keeps to how recent you said jobs must be (issue 307)
- **Your computer's own chat costs nothing while it waits.** It woke itself about twelve times a day to keep listening, re-reading its whole history each time with nothing to do. Now a chat that sends it work also leaves a small note in your copy, and the computer's chat checks for that note once a minute without Claude, waking only when work is there; a chat already open the old way moves over by itself once it has the update, and if it is ever woken often with nothing to do, that is reported by itself (issue 322).
- **A job listed under an employer's web address, a short code or a team name counts as that employer.** Some job sites name an employer as "jobs.<name>.com", with its name run together, with a number on the end or as "<Name> Engineering". Those were treated as different employers, so an employer you have an open application with was not held back, a role you had already applied for could come back as new, and one role could show twice. They now count as the employer your own records name, and a listing marked "Internal" in its employer's name is left out like any other job open only to the employer's own staff.
- **Asked for 10 jobs, a search no longer stops at 7 when more were there.** A search picked one role per employer before checking where each role could be done, so at some employers it kept a remote role in another country that was then left out, while the same employer's role near you had already been set aside as a duplicate. It also kept only its top 60 jobs, many of which could not be shown, so cutting the list again after a change could not refill it and said the search had no more. Every rule a job can be checked against now runs first, the search keeps a reserve of good jobs to refill from, and when that reserve runs out it says so rather than that there were no more.
- **A job search asked for in a chat keeps to how recent you said jobs must be.** The instructions a chat follows to run a search gave it a fixed age of 14 days (and in other places 7), which replaced your own choice, so with yours set to 10, jobs up to 14 days old took places on your list. A search now uses your own setting unless you ask for another for that one search, and says at its start which it is using.
- **A remote job in the neighbouring country that needs its citizenship is left out.** The check for jobs you cannot take knew only the wording written for your own country, so a posting saying "You must be a U.S. Citizen to apply" got through and was ranked. The app now knows how postings in the United States, Canada, the United Kingdom, Ireland, Australia and New Zealand ask for citizenship, residence or a security clearance, and leaves out a job that needs one you do not hold, quoting the sentence. Your own country's citizenship is never held against you if you have it.
- **A job you bring back stays on your list.** A job left out only because it was a day or two older than you asked for could be brought back, but it never showed on your Jobs list, and when the search's list was rebuilt it was dropped again. A job you bring back or keep now stays on your list through every rebuild, unless you set it aside again or its employer takes it down.
- **Employers nobody has checked against what you want no longer take the top of a new list.** A search put employers it knew nothing about above the ones you had named, and they were only checked one by one afterwards, so each one that fell short took a job off your list. They now wait below the employers you know until checked, the search lists them so they can all be checked at once, and the list is then cut again with them where they belong.
- **A search says what each job site and employer site gave it, and which could not be read.** A search could say a quarter of its searches had failed when almost none had, and said nothing at all about employers' own job sites it never managed to read. It now lists, for each site, how many searches it ran, how many failed and how many jobs it found, and names each employer site that gave nothing, with why.
- **A search that finds fewer jobs than you asked for looks further by itself.** Asked for 10, a search that found 7 stopped and said there were no more. It now checks itself first: it says it has looked at every job that passes your rules, names any site it could not read, and searches more widely on its own when there is time left in the search's hour, saying which it did.
- **A job is lifted for the kind of employer you want only when the employer is that kind.** The words that lift a job for an employer's industry or way of working were read anywhere in the posting, so "Travel Requirements: 15%", travel cover in a benefits list or "stakeholder engagement" lifted a job as if the employer were a travel company or a consultancy, and "hybrid" alone counted as good work-life balance. They now skip benefits, the equal-opportunity paragraph, travel asked of you and where you work; a lift for working terms needs the terms themselves ("flexible hours"), and one for a kind of employer can read only what the employer says it is. The jobs on your page are scored again by themselves, and your own scoring words are marked with where each one reads (Profile upgrade: `leverage-scopes`). (issue 306)
- **The employers you named are no longer skipped when their job site asks to slow down.** A search asked many employers' job sites on one host at once, and when a site answered "too many requests" the whole employer was skipped for that search, often the large employers you named, with nothing said. Now a few are asked at a time, an employer whose site asked for a pause is asked again once the pause is over, the site's rules for robots are remembered for a day, a job whose page would not load is kept and read later in the search, and the search says which employers' sites it could not read (issue 302)
- **A search run again soon after takes minutes, not another 25.** Nothing a search found was kept for the next one, so running it again nine minutes later, after changing only how jobs are scored, asked every job site the same thousands of questions again. What each site answered is now kept a few hours beside your searches (never saved with your files), and the text of each job for two days: a search run again soon asks only what is new, and never uses an answer older than that (issue 309)
- **A slow job site of your own no longer keeps a search waiting.** Job sites that ask to be sent a question only every few seconds kept every search waiting about 13 minutes after LinkedIn and freehire were done, for about one job in a hundred of what reached your list, mostly by asking for each employer you named, round after round, where the site had never had them. Such a site now stops a minute after LinkedIn and freehire finish, its most useful questions asked first and the rest asked in the next searches, and an employer a site had nothing from is not asked for there again for a month (issue 301)
- **Your saved search records stay small.** Every search added about 1,700 jobs it had only seen to your record of jobs already seen, each written out in full, and kept every job its own first checks left out, so after two months the two had grown to about 78MB, copied into every new chat and every save. A job only seen now keeps when it was seen, and its title, employer and place while a repost of it can still be recognised; a search's list of what it left out keeps a few of the jobs its own first checks left out and counts the rest, every count on your page the same; and a save says when one of these files grows too big. Records already grown are shortened in the background (Profile upgrade: `seen-compacted`, Profile upgrade: `left-out-slimmed`) (issue 310)
- **A chat running a job search reads a short card, and says truly how the jobs were ranked.** The instructions a chat read to run a search ran to several thousand words, and their first part described ranking by Claude, with a second check on the best jobs, that a search does not do: a search ranks jobs by fixed rules, at no cost in Claude's time. The instructions are now a short card (the one command, what to pass on, where to stop) that says how jobs are ranked, about a third of the size, so every search chat costs less; the reasons behind each rule are kept beside it (issue 312)
- **Chat's answers read cleanly and never end at "I can't".** The page's own quick answers showed markdown raw, with asterisks around names and "- " before list items, and sometimes said what they could not do instead of passing the question on. Lists and bold now show as they should in every answer, and a question the page cannot answer goes to Claude by itself.
- **Chat's Latest button only shows when there is something below.** Opening Chat from a long screen showed "Latest" for a moment over a conversation that already ended on the screen. It now waits until Chat is drawn before deciding.
- **A booked interview day is on your tracker too.** When an interview's day was booked after it had been noted as still to choose, the tracker kept saying the day was not chosen, so a chat reading it first could tell you the interview was not booked when it was. Booking a day now adds it to the tracker as well, and the update puts right any already booked. Profile upgrade: `interview-days-noted`.
- **Something booked on another country's clock keeps its time zone.** A call added to Coming up from a chat could not say which time zone it was set in, so a time in another country's zone was read as yours; it now keeps the zone it was booked in, and a zone it cannot place is refused out loud rather than dropped.
- **Partners and principals at consulting firms are found as the people who hire.** A people search held them back as ordinary colleagues and went on to other employers, saying nobody on the hiring side was found at that firm; they now count as hiring leaders, like a director or a head of a team.
- **A job search or a people search you ask for in a chat shows on your page as its own card.** Asked for both at once, the page showed one "busy" line for the two, or nothing at all, so it looked as if neither had started; each now has its own card on your page from its first step to its result.
- **An employer you turned down stays turned down, however it was written down.** An employer added to your turned-down list in a slightly different form than the app looks it up by (with a hyphen, with "Insurance" on the end, or under its French name, "Assurance et services financiers") was never matched, so its jobs kept reaching your list with nothing said. Each one is now read the way every employer is matched, and Your rules takes it off with one tap as it does the rest.
- **A penalty you set for how a job ranks now counts on every job.** A preference that should move a job down, such as long or unpredictable hours, was cancelled out on any job that was otherwise a strong match, so it changed no ranking. It now counts in full, and a preference for or against a kind of job says its own reason instead of "job family looks wrong".
- **The jobs already on your page are scored again when how jobs are scored changes.** A change to how jobs are ranked, yours or an update's, used to reach only your next search: the jobs already on your page kept their old scores until they left it. Each search now keeps the text of the jobs on its list, and the jobs on your page are scored again by themselves after such a change, each staying where it is. Profile upgrade: jobs-rescored.
- **Signing in to LinkedIn on your computer is one card that says where.** Its "Open the chat" button opened a view of that chat without Claude's browser, so the sign-in could not happen there. The card now names the chat to open from your list of chats in the Claude app on your computer and gives the steps, keeping you signed in among them, and one card covers every read waiting on that sign-in. A sign-in already waiting when you update gets the new card by itself.
- **A people search reads each profile before showing anyone.** With your computer set up to read LinkedIn, it showed people and drafted notes, recruiters' included, from search results while you were signed out, without asking. Now it waits for your sign-in and shows nobody until their profile is read, wherever you asked for the search; notes from search results only if you choose them.
- **Claude's own chat on your computer stays open without asking you.** It asked whether to keep it open as your computer's chat; that is now simply how it works.

- **Old chats leave your chat list the morning after, as they should.** Each morning the page's old chat and the brief's old chat stayed for two or three more days, so two "Job search page" and two "morning brief" chats sat side by side: the daily tidy-up could not see that their work was already saved on GitHub, and it waited for yesterday's page chat to put itself away, which it never did. It now checks GitHub itself, and puts each old chat away once its work is proven saved. Chats already piled up are cleared by the first tidy-up after you update, and one whose work never reached your main copy is kept a week at most: its saved work stays on GitHub.
- **Claude's chats have short, plain names that say what each is for.** The chats the app keeps in your list had long, mixed names that were cut off ("Job search: morning brief", "Job search page", "Job search: on your computer") and did not say which were safe to delete. Each now starts "Last Job Search", then one plain word: "Brief" and "Your computer" stay for good, "Page" is replaced by a fresh one each day (an older one is safe to delete), and a one-off job says its task and day, such as "Last Job Search · Finding jobs, 16 Nov". The chats you already have take the new names by themselves, and your page's Settings says which chat answers it.
- **The chat that starts work on your computer is renamed like the app's other chats.** When the app's chats were given short names starting "Last Job Search", this one was missed: it was still made and kept as "Job search: starts chats on your computer", beside the renamed ones in your list. It is now "Last Job Search · Computer link", short enough to read whole in your list, and one you already have takes that name by itself at the next daily tidy-up, once. Where your page asks you to open it, it names the chat as it is called in your list: the old name until it is renamed, or for good if Claude was not allowed to rename it, since it holds your OK to use your computer.
- **A busy day with your page no longer costs ten times a quiet one.** The chat that answers your page was replaced by a fresh one only once a day, and every message it handles re-reads everything it has said so far, so on a day of many taps it grew huge and one day cost over ten times the day before. It now hands your page to a fresh chat as soon as it has grown long, at a quiet moment and never in the middle of a job, carrying what was in hand; nothing you asked for is lost. Your page's Settings also says roughly what answering it cost today.
- **An old "starts chats on your computer" chat is named once on your To do.** When a newer one replaced it, the old one stayed in your list for good: it holds your OK to use your computer, so only you can archive it. Your page now names it, with its day, until you tap Done.
- **A reply is no longer held up by the save that follows it.** The save ran entirely after Claude's turn ended, so at the end of almost every turn the cloud found the work not yet saved and sent Claude back to save it again, or to wait minutes for the save already running. The work is now saved to GitHub in a few seconds before the rest of the save goes on by itself, so the turn simply ends (issue 271).
- **Claude is no longer told about "unpushed" work that is already saved.** After your copy took in what other chats had saved, the cloud counted all of it as this chat's unsaved work (53 where 2 were its own), turn after turn, even in a chat whose only job is starting chats on your computer. Each chat's saved copy now moves along with it, so only real unsaved work is ever counted; a chat already caught in this is put right by its next save or page update (issue 281).
- **A chat that has been put away no longer shows as busy on your page.** When a fresh chat took your page over and the old one was put away, Claude's work panel could keep the old chat's line ("reading 40 postings, about half done") for work nobody was doing. Putting the old chat away now takes its line off, and every tidy-up and page update clears the line of any chat already put away, so one left behind clears by itself (issue 318).
- **A LinkedIn profile read on your computer is not queued a second time.** A read that finished just before midnight was queued again just after, for the same people, because what your computer saved had not reached the cloud yet; the repeat waited for your computer and no other chat could close it. A read finished in the last day now keeps its people off the next one, and a chat in the cloud can close a repeat once every profile in it is shown to be read and saved (issue 318).
- **In the app maker's own copy, every chat the page's chat starts can file app bugs straight away.** Each fresh page chat, job chat and the chat that starts chats on the computer now attaches the app as well when it starts, so a bug it meets is filed without asking again in that chat. Nobody else's copy is changed: only the app maker's own files app bugs (issue 318).
- **Saving no longer wakes the page's chat twice.** Every save made a short-lived request on GitHub, and the cloud woke the chat that answers your page twice for each one, a turn spent reading its whole history just to do nothing. Those two notices are now stopped before they reach Claude, so saves stay silent and cheap (issue 272).
- **Work for your computer starts when it should.** The chat that starts Claude on your computer was told it had no way to do the one thing it is for, because of how it listed its own tools, so a LinkedIn read could wait for good; it now starts it.
- **A job on your computer no longer waits days on one chat's setting.** When the chat that starts Claude on your computer drops out of Auto, which can happen after Claude restarts it, it now notices at its next wake instead of only when a job is refused, puts one card on your To do at once, and starts the job by itself within minutes of you switching it back, with nothing more to tap or send.
- **The card about that chat's setting says what it is.** It said "Claude needs your OK" when nothing in that chat asks anything; it now says it is a setting in that chat, that nothing pops up, and gives the steps, and the chat gives exactly the same steps if you write to it.
- **No chat on your computer is left for you to delete.** When a newer chat took over as your computer's own chat, the old one stayed in your list beside it, and your page said a job's chat was yours to delete; Claude now puts the old one away, and nothing tells you to delete a chat.
- **The chat that starts Claude on your computer does only that.** The day's update check and the check at the end of each turn told it to refresh your page, start improvements and report app problems, which is other chats' work, and held it until it did; it now takes the update and nothing else.
- **Research saved today reaches your cover letters.** For an employer researched more than once, the letter writer was given the six oldest facts on file, so anything found since never reached the letter, and an old fact whose words had since changed on the employer's site was offered and then refused by the check. It now gets the newest facts whose words were checked on the page first, and leaves out any the employer's page no longer says (issue 314).
- **A referral ask the app wrote can be saved as your draft.** The ask was allowed 90 words when written, then refused as too long for a follow-up (280 characters) when saved, so it had to be cut by hand every time. It is now checked as the referral ask it is, by the same limit, and its usual last line is shorter (issue 315).
- **A job can show a different title on different resumes, where you have agreed one.** If a role may be shown under another title for some kinds of job (a more technical title for data science roles, say), list it with that role's `titles` in `profile/roles.py`. Each resume then prints the one its kind of job gets, and checking or remaking that resume later keeps it, with no profile edits between resumes. A role with one title prints as before (issue 316).
- **A time shown in your device's own zone names its day where that is another day.** On a phone or computer set to another time zone, each time says both, as "13:00 London time (3:00 here)", and the time there never said its day, so 3:00 the next morning read as the same day. It now says "13:00 London time (Thu 3:00 here)" in Coming up, on the Brief and on an interview's card, and on a phone the time's column is a little wider so the day fits on one line (issue 334)

## [4.16.1] - 2026-11-12

### Changed

- **Interview preps are easier to use in the call, Find people reaches the number you ask for, and computer jobs reach your page at once**
- **Interview preps are easier to use during the call.** On a wide screen it uses the width, with each part's opening lines beside its likely questions and staying in view as you read them; the lines you say out loud are bigger and everything else quieter; your opening is shown once; the questions your opening may lead to sit in one line under it; a follow-up opens right under the question you tapped, three deep, with the way back; the quick lines at the foot say what each gives ("Give me a moment", "Could you repeat that?"); and the questions to ask them read as plain lines.
- **Interview preps read the way you would really say them.** Answers no longer end on a line added to lead into the next question, short points are whole phrases in your own words instead of pieces cut from the answer, your introduction is written once as the answer to "Tell me about yourself", the questions to ask them are a short reason then the question with nothing pasted in brackets, and in a round with coding and a personal story the questions about the work sit in the coding part. A prep already made stays as it is, so nothing you are reading for an interview changes under you.
- **The chats Claude makes are explained.** README.md, "The chats you'll see", says what each "Job search" chat in your list is for, which stay and which are put away by themselves, how many to expect, and the one time you open one: to let Claude use your computer, once. HELP.md and COMPUTER.md point to it.
- **LinkedIn work on your computer no longer asks you to tap Allow each time.** After the first job on your computer, the chat there stays open as "Job search: on your computer" and takes the next ones by itself, with no Allow, and the people it finds reach your copy as soon as each job ends. If that chat has been closed or does not answer within a few minutes, Claude starts one the way it did before, and that one stays instead. Nothing to set up: it starts with your next job on your computer.

### Fixed

- **A read of your page just made is never called months old.** Where the computer's clock and the times on its files differed, a chat judged a fresh read of your page's work as stale and would not queue or report anything from it; it now measures both on the same clock.
- **The morning brief gives an interview's time in your own time.** An interview booked in another time zone was given at its own clock time with no zone named, hours off for you. It now reads, for example, "tomorrow at 01:00 (19:00 Toronto time)". What an employer sees keeps their own time.
- **A link to someone on hold opens straight on their card.** It landed on Contacts with the On hold group still folded, so their card could not be seen; the group now opens on them.
- **A connection request nobody accepted in three weeks says to withdraw it.** It stopped counting against its employer then, but nothing told you to withdraw it: its card still said it had not been accepted yet, To do had nothing, and its date was the follow-up day for after they accept, so two requests sent one day showed two days. Now its card and To do say "Withdraw your request to Wren: it has waited 3 weeks", dated by that day (issue 261).
- **Follow-ups and new notes share one limit at each employer.** Someone whose follow-up fell due stopped counting that day, so new notes went to the same employer beside the follow-ups, and four or five people there had an unanswered message at once. A follow-up owed now holds its place until it goes, a new note there waits behind it and says which follow-up to send first, and Held back for now says the same (issue 262).
- **Find people finds the number you asked for.** Asked for 20, a run read the 10 people on its list, wrote 8 notes and said it was done, with nothing about the other 12. The number you choose is now the target: the run keeps looking at the next employers and reading until that many have a note, and it can no longer finish short of it. Only when no good people are left within your rules does it stop early, and then it says so plainly ("12 of 20: no more good people at your employers right now"), kept as part-done rather than done. While it reads, its card counts the people being read ("9 of 14 read"), never more done than there are: it once read "14 of 12 done". It also looks across your whole area rather than your city alone (people who list the metro area or a town around it were never seen), sets an employer aside only when nobody there fits (not when the people who fit are already written to, or the employer already has people waiting on a reply, which lifts as soon as someone answers), never takes a mutual connection named on someone's result for a person of their own, and leaves out someone a read of their profile ruled out until something new is known about them. The people it adds show their employer's proper name, never it in lower case, and contacts already added that way get it back by themselves. Profile upgrade: `employer-names`.
- **Claude checks your page again before saying a job is still running, and never queues the same job twice.** Asked for more people after a Find people run had finished, Claude said the run was still going and nothing needed doing, from a look at your page taken before it finished, and the same request was later queued twice. Claude now looks at your page afresh before queueing work or saying nothing is waiting (`tools/app.py` `ask` and `wake`, `page_reads.read_age_s`), and asking again for work already on its way to your computer says "That's already on its way" instead of queueing it again (`page_db.already_asked`, issue 255).
- **A job's results reach your page as soon as it finishes.** A "Find people" job on your computer drafted eight notes and then took about twenty minutes to show them (issue 254): bringing the page up to date rewrote most of your contacts, because each card carried its links to everything else at its employer, and it published the whole page again from your computer, though the page was already current. Now only what the job changed is written, in one go: the links are kept beside the cards and put back as the page reads them, and a long list is cut where each item says, so new people leave the rest of it alone. A job's finish never publishes the page; where its code really is behind, the chat that answers your page does that. Gone with it: `app_lists.CHUNK_MIN` and `app_lists.CHUNK_CUT`, `page_db.PART_MIN_BYTES` and `page_db.PART_CUT` (`app_lists.CHUNK_SPAN` and `page_db.PART_SPAN` now say how big a part is).
- **A To do row's buttons sit at its end, beside its bin.** On a wide screen the buttons of each row in a card like "Messages to send" stood in a column halfway across the card, with empty space after them and the bin alone at the far edge. They now sit together just before the bin, lined up from row to row; on a phone nothing changes.
- **A row's short line under a name no longer has a gap in the middle.** Where the line about someone wrapped (their headline, then "wrote to you 9 Nov"), the dot between the two was hidden and left a wide space mid-sentence. The dot now shows wherever words stand on both sides of it.
- **A job's title no longer starts with a language tag.** Some job sites put "en - " or "fr - " before a title, so a job read "en - Senior AI Developer". Searches now leave the tag out, and jobs already found are shown without it.
- **Someone on hold is shown once in Contacts.** A person on hold, with their follow-up kept back, was shown twice: in the main list and again, the same, in the folded On hold group at the foot. They are now only in the On hold group.
- **Starting Claude on your computer asks you on your page, once, and never says your computer is off while it is on.** When Claude needs your OK in the chat "Job search: starts chats on your computer" (tap Allow, then switch it to Accept edits and back to Auto), To do now shows one card whose button opens that chat, and the work's line says the same; it promised a card before and none came. Claude starts chats on your computer only in Auto, so none stops on a permission box, the chat that starts them takes the app's updates every time it wakes, and the work's line says "Starting on your Mac" while it does. A LinkedIn sign-in needed on your computer is made in that chat, whose card opens it, and is seen as soon as you have signed in; work waiting behind another there says it is waiting its turn, never that you are signed out; and a finished chat there wakes the one that puts it away.

## [4.16.0] - 2026-11-12

### Changed

- **Interview preps open everywhere and read well during the call, questions in Chat are answered first, and the week's problems are fixed**
- **In the app maker's own copy, a problem Claude works round is reported then, not only one pointed out.** When one of the app's commands refuses something and a chat gets round it another way, the refusal now hands it one command, `python3 tools/app_bug.py met`, which checks the words and reports it for the app (or adds to the same report), and a complaint that something was not reported is reported too (issue 240). Nothing changes in anyone else's copy.
- **When someone offers to refer you, their employer's open roles are checked first.** Before a reply to an offer to refer, or a follow-up to someone at an employer, is drafted, that employer's careers board on file is read and scored against your search: a role that fits makes the message a referral ask naming it, with the job on the card; with none, the plain message says "No open role there fits yet", and someone who offered waits for a role there, written to when a search finds one; an employer with no board on file is said so (`tools/employer_roles.py`).
- **A question you ask Claude on your page is answered first.** A question typed in Chat is answered on its own, so it never waits behind message changes, redrafts or drafts asked for before it, and an answer that changed nothing on your page shows as soon as it is written.
- **Your live interview prep is written to be read during the call, not learned.** Each answer has three to five short points that never repeat the script, and a script in your own voice that starts on the point and leads into the likeliest next question; next questions go three deep, each answered; a coding round carries its steps, what to say when stuck, the cases to name and handy code; and every hard word, the employer's own too, is explained in plain words, what it means there and an everyday likeness. Preps for interviews still ahead are made again.

- **An interview's live prep is easier to use during the call.** Nothing needs opening: every answer shows its short points and, under them, a script you can read aloud (one tap beside find puts the script first, or say so once and Claude keeps it), find stays at the top, and each follow-up is a choice that shows its answer and the next ones, three deep, with a way back. The part you are reading is marked in the row of parts as you scroll, and on a phone that bar shrinks to one row once you are reading, so more of the screen is the prep. A word's meaning opens in a small box when you move onto it or tap it, never over the line you are reading or the next one, and never by itself under a resting mouse. Numbers are bold, a row of short lines to say when you need a moment stays at the foot of the screen, each said over the row and fading after a while, and a coding round says what to say first, then the problem's answer, then its steps as a short checklist, then the edge cases and handy code.
- **The maintainer's releases take one command.** `python3 tools/release.py cut X.Y.Z --headline "..."`
  names and dates the version on its own pull request, so merging that pull request is the
  release. The release notes open on that headline, then what is new, changed and fixed. The
  check that no public name goes unannounced reads the newest release's own files, so the
  snapshot a release wrote is gone, and with it `public_names.snapshot`, `public_names.stale`,
  `public_names.SNAPSHOT` and `release.names_kept`. `python3 tools/readme_pictures.py shoot`
  takes the README's four pictures from the sample page and names them.

### Added

- **The app's maker hears of its bugs without anyone passing them on.** A bug met in the maker's own copy is filed for the app by itself and fixed by a scheduled builder; nothing changes for you.

### Fixed

- **Finished chats are put away with nobody watching.** A chat on your computer, and the chat that starts them, were refused archiving by Auto's own check (#243); `.claude/settings.json` now allows it. Only your own chats can be put away.
- **One morning brief chat in your list.** When the brief moved to a fresh chat, the old one stayed beside it for two more days under the same name, so two "morning brief" chats showed. The old one is now put away at the next tidy-up.
- **The weekly builder can attach the maintainer's copy on its own.** A scheduled chat in Auto was refused `add_repo` by Auto's own check and stopped before doing anything; `.claude/settings.json` now allows it, the way the app's own chats already attach the app. GitHub still attaches only what the person has granted.
- **Two chats logging the same sent message at once both say it is done, on Windows too.** On a Windows computer the second chat could wait half a minute and then say "Your messages are being written right now", and every message logged in the next two minutes waited as well; one chat could also be refused because the other was reading the message at that moment. A chat that read your page while the other was half way through logging it said "look again". Each now waits for the other and says "Already logged", and the message is logged once.
- **A change made today says when.** "Last change: the message rewritten, Wed 11 Nov." on the day itself did not say which rewrite was newest; it now reads "today at 21:58", and an older one its day.
- **A resume says ready only once you can download it.** After a resume was made for a contact, Claude's work said it was finished and ready while a second item, "Make the files downloadable", was still running, and the resume could not be had yet. Making it downloadable is now part of making the resume: its one card says it is on its way until the file can be downloaded, and so does the person's own card.
- **Claude's work shows its queue.** With several things asked for in a row you could not tell what was running, what was waiting or in what order. A short line over the cards now says what runs now and what waits next, in order, and a big job like a resume says it runs in a chat of its own and does not wait for the others.
- **A resume you ask for starts straight away, whatever else Claude is doing.** A resume for a contact asked for just after a few message changes waited until every change was made, at "Getting started" for eight minutes. Big jobs like it now start first, in a chat of their own, and run beside the changes; one asked for while changes are being made starts between them.
- **A resume made for one of your contacts says how long it really takes.** Its card counted on about six and a half minutes when it takes about fifteen, so it sat at the end of its bar and looked stuck. It now counts on fifteen, and any work that runs past its usual time shows how long it has run instead of a full bar.
- **An email reply has its subject, and the address they gave is on their card.** A reply to be sent by email was drafted without a subject until you asked for one, and an email address someone gave in a message stayed in the conversation, to be found and copied by hand. Now the email is drafted with its subject from the start, and the address is kept with the contact and shown on their page and beside the draft, with Copy.
- **An email address in a reply no longer means "send your resume".** Someone who only gave their address to set up a call got an email drafted with your resume attached, a resume made for them, and the send counted as one they asked for. Now that is an email setting up the call, with nothing attached; your resume goes when they ask for it, a CV or your background, or a role is being discussed.
- **A resume someone asks for is made with the reply.** When a contact asked you to send your resume, the reply pointed at your general one and nothing was made for them until you noticed and asked. Now a resume made for that person is started with the reply, the reply says so, and the two arrive together.
- **A message waiting on its resume no longer says Ready to send.** A reply that goes with a resume Claude was still making said "Ready to send" with "I sent it" on, before the resume existed. Now the card shows the resume being made, with its progress and Stop Claude, and "I sent it" comes back once the resume is ready.
- **A rewritten message is never copied before its new words arrive.** After you asked for a message to be changed, its card showed the old words with "Finished" under them and Copy still on, so Copy copied the old message. Now the card and Claude's work say the new version is on its way, and Copy and "I sent it" come back as soon as the new words are on the card.
- **An update to your page sends only what changed.** After an update, Claude copied a list of a couple of hundred of your page's files by hand, and a list that came out short or wrong put the whole page up again, about 1 MB in seven goes. Now it works out what changed from its own note of the last time your page went up, sends just those files, and asks for the list only when that note cannot say, refusing one that was plainly copied wrong (#229).
- **A question in Chat says where it stands under itself.** A question asked while other work ran got a grey Claude message, "Putting the change on your page first", that read like the answer, one more for each question, and nothing on the question said whether it was waiting or being answered. Now each question shows a little spinner under it, Waiting its turn, Sent to Claude, Claude is answering or Putting the change on your page, gone once its answer shows, and Claude says nothing in the thread until it answers (#234).
- **The text copy of your resume says "AWS", not "A WS".** The plain-text copy kept beside your general resume, and the short copy to paste beside it, split "AWS" in two in a bullet and a certificate, though the PDF read it whole; a recruiter or a form you pasted into got "A WS". Both now read as the PDF does (issue 236).
- **A warning on a changed message can be acted on.** Once a change to a message was made, the chat could neither improve its wording again nor undo it, so a warning it was given went unanswered; it can now do either, and a change someone else made in between is still never written over.
- **Several replies sent in one message are all answered on your page.** Screenshots of three people's replies in one Chat message got three drafts, but the page said only that the first was ready, with one button. Now the answer names every person drafted for, with a button to each card (#228).
- **An interview with two parts is prepared as both.** A round with live coding and then a personal experience interview was prepared as one personal interview for the whole hour, with nothing for the coding and no words explained. Now each part is prepared on its own, in the order and for the minutes your written prep gives, and a prep that uses words of the work is not finished until they are explained.
- **A change you ask for to a message is made the first time.** The chat making it was given the request's name where the tool wanted its file, so it was refused and tried again another way; the tool now takes either.
- **A bug the app's chats report is reported once.** A chat now looks for the same report, open or closed in the last month, before filing; where it finds one it adds what is new to it instead (issue 221).
- **A follow-up you marked as sent stays sent, and one put on hold goes with the people on hold.** Once a chat had logged "I sent it", the card could go back to "Follow-up ready" with the date of the message before, and a follow-up Claude had put on hold could sit in the main list with its draft open, whenever the list of messages was brought up to date before the person's own record. The card now goes by what was done to the message to them until their record catches up: Message sent, its To do row gone, or On hold in the folded group at the foot of Contacts.
- **Read your prep and Practise 3 questions open your interview prep on every device.** On a phone, in a browser and in the Claude app they looked pressed and opened nothing: the page tried to write onto the prep as your page's store hands it over, which is read-only, and stopped before the prep was drawn. The page now works on its own copy, and its tests read records the way your page does.
- **No follow-up is drafted for someone who has not accepted your connection request.** A note sent with a request and logged as an ordinary message stayed a message when your LinkedIn download was taken, so a follow-up was drafted for someone LinkedIn still showed as Pending. Taking the download now logs it as the request it went as, while their name is not among your connections: nothing is owed them until they accept, and the request is listed to withdraw after three weeks as any other. A tidy of messages logged twice keeps the note as a request the same way (issue 220).
- **A connection request logged as a first note reads "Request pending", never "Follow-up ready".** A note that went with a connection request, logged as a first message on a contact whose channel is a connection request or whose summary says one was sent, fell due for a follow-up fourteen days on, with "Draft the follow-up" on the card and in To do. It is read as the request it went as: nothing to send until they accept, and one to withdraw after three weeks. A record whose note says no more messages ("Follow-up limit reached: no more messages unless they write") is never offered a follow-up on the card, in To do or by the drafter, and a change a chat makes to someone shows on their card at once, never the old record beside the new answer while another chat's save lands (issue 242).
- **A follow-up is written for the person it goes to, or held.** Most of one batch of follow-ups were the same two or three sentences with only the name changed, and each was offered as ready to send. Those are now written again from each person's conversation before they are offered, and any already waiting are set aside (kept). A follow-up is held where the conversation ended (they pointed you to the careers site and you answered), at an employer where you are in interviews or a referral is under way, and where the person's own notes say not to check in.
- **Read your prep and Practise 3 questions open your interview prep in the Claude app on a Mac.** Both flickered and opened nothing: the app moved the page's address as the prep opened, and any move of the address closed it at once. A prep, a person or an application now stays open until you close it or go Back.
- **Steps for your computer name its own keys and menus, on a Mac, Windows or Linux.** The steps to show Claude's browser, keep your LinkedIn sign-in and let Claude start chats there named a Mac's keys first and said nothing of Linux; each computer now gets its own, and a computer not known yet gets all three in one line.
- **A chat with Claude's browser reads profiles itself, whatever its tools are called.** Only the short words counted, so a chat holding the browser by its full tool names left the reading to your page.
- **A role set aside with no day is held again.** Since 4.15.0 one written without a day, as a check of your own or an older tool might write it, was not held at all until something dated it, and your own checks that set one aside failed on the update. It now holds as if set aside the day it is first read, and the next save writes that day on it, so it still comes back about six months on and nothing is held for ever.
- **A chat on an older version starts once when it takes this update.** The update check its start asked for changed how a chat starts and said to start again, so the chat went through the whole start twice. The update now carries the start on itself, on the new version, and the chat follows those steps once.
- **A time from another zone stays in its own column on Coming up.** "15:00 Toronto time (20:00 here)" ran under the title, over the row's line of facts and into its pill on a laptop or tablet; it now wraps in a wider time column, the same on every row so they still line up, and the page's checks fail on any words drawn over other words or over a button, on every screen, at a phone's, a tablet's and a laptop's width.
- **An interview's More holds only what is rare.** It opened eleven lines deep, with when the prep was made, the employer's other people, a tip about the pencil and Edit the prep among its buttons; when the prep was made is now on the card's line of facts with the pencil beside it, and More keeps Practise with Claude, Update my prep, New day, the calendar on a practice day and Something else, on To do as on Coming up.
- **Updates you set to come by themselves stay that way.** Chats kept waiting for your word because of something said weeks before: an old note on your computer in words the app did not read as about updates, or the chat's own earlier messages. Those notes are removed now, every chat is told your setting is what counts, and saying "stop waiting for my word on updates" no longer sets the opposite. A new chat also starts on the newest version your copy follows, not the one from that morning.
- **Asking a recruiter for an update is never taken for how the app updates.** Words like "don't ask recruiters for an update" or "no status update emails" could change your update setting, and a note saying so could be removed from Claude's memory on your computer. Only words about the app's own updates count now. Where something you said about updates earlier was never saved as your setting, you are asked once which you want. Profile upgrade: `updates-said`.
- **"Only update when I say" is understood.** Said without naming the app, it set nothing; an update to your resume or CV is still never taken for the app's.
- **A note on your computer that agrees with your update choice is kept.** Where your choice was not yet saved in that copy, the note was taken for one that disagreed and removed.
- **Your page never says your computer is off while it is on.** A Mac connected that day read as off on a check-in from the day before, so Start it now did nothing; the computer's own connection now counts, and the chat that can start Claude there is woken.
- **Your computer's row on your page follows your own list of computers.** The row and its To do card were drawn without it, so a Mac on all day was said to be off, with "it starts by itself" when nothing would start it; the list Claude last saw is now kept on your page for six hours, and the card says the work starts the next time you use the page.
- **Start it now, Try again and a LinkedIn sign-in on your page start work on your computer straight away.** Work for your computer was started only by the next morning's brief, so a read could wait 16 hours; now each time Claude answers your page it starts that work too.
- **Work for your computer is passed to the chat that can start Claude there.** The part of Claude that answers your page cannot list your computers or start a chat on them, so it said your computer was off, or that another chat would start it, and nothing did; it now hands that step back to the chat that can, which does it at once.
- **A computer asleep gets one chat at a time, and every chat Claude starts there is put away.** With your Mac asleep or Claude closed on it, a new chat was started there every half hour and the earlier ones were forgotten, so several started when it woke and most stayed in your sidebar; now Claude waits for the first, and puts away every one it started.
- **Claude starts on your computer in the folder that holds your job search, and finds it there.** With two folders shared on one Mac either could be used, your computer's own name never matched its connection, and a copy four folders down or beside another copy was missed; when no shared folder holds it, your page now asks you to add that folder.
- **A user folder with a space in its name no longer cuts off work for your computer.** The paths Claude passes on for waking the chat that starts work on your computer, and for keeping your list of computers, were read only up to the space; they are now quoted.
- **A computer with no name is called your computer, once.** Where its name was not known, your page could say "your your computer".
- **Saving your work no longer wakes Claude for nothing.** Each save could leave Claude following its own updates, every one a turn on your page's chat; the save steps now say never to follow them, and to stop at once if it was started anyway.
- **A LinkedIn download you add on your page is taken straight away.** Its tap could wait through several rings, as Claude was told to stop before reading the files; reading them is now the first thing it does, with every file named.
- **Settings and Your rules say what your last search left out.** Roles, Where and Pay said "38,547 left out lately": a month of searches added up, each cutting the same jobs again. Each rule now gives the number Jobs gives for the search it shows, however long ago that search ran, and no number before your first search; an employer you turned down counts each job once over the last 30 days.
- **LinkedIn signed out on your computer goes on your page, not into a chat there.** When a read on your computer found LinkedIn signed out, the chat there could write the steps in its own conversation and keep the job, a second sign-out the same day above all. It now always puts one Sign in to LinkedIn card on your To do and leaves the read waiting there: your Done, or signing in on the page, sends it on.
- **Work stuck on your computer says why on your page, with one button.** A read held there while LinkedIn was signed out showed as running with nothing to tap, and you could be sent to a chat to sort it out. Now its To do card says what is wrong and gives the one thing to do; an approval waiting in Claude's chat that starts work on your computer links that chat by name; and one that stops answering is replaced by itself instead of asking you.
- **A LinkedIn sign-in on your computer that does not last is asked about once, and no longer stops the day.** If LinkedIn signed out again soon after you signed in, Claude saw nothing wrong with Claude's browser and could stop reading for the whole day, saying LinkedIn had asked it to slow down. Now your page asks you once, before you sign in again, to have Claude's browser keep the sign-in, with the steps; your Done is remembered, reading carries on once you sign in, and signing in on your page lifts a sign-out stop by itself.
- **Every LinkedIn read on your computer asks on your page, whichever chat runs it.** A read taken by a chat already open on your computer, or by Claude's helper using your computer's browser, could still ask you to sign in, or tell you about a check, inside a chat you never see. It now always goes on your page.
- **A chat that needs switching to Auto asks on your page, with a link to it.** When Claude could not start a chat for your work because the chat starting it was not in Auto, it asked you inside that chat, often one you never see, and waited there. Now your To do has one card that opens that chat, with the steps, and Claude carries on by itself once you have.
- **A follow-up still to be rewritten is never shown as ready to send.** Where your own rules for messages ask for more than Claude's short follow-up says, the run listed it to rewrite and still put it on the person's card as ready to send, and the next run finished it unchanged; it now reaches the card only once it is rewritten and passes its checks.
- **Follow-ups already on a card that were never fitted to your rules come off it.** Claude's short follow-ups that earlier runs left on a card, word for word, before they were fitted to your own rules for messages still said ready to send; each is set aside (kept) and written again to fit your rules first. A draft you or Claude wrote or changed, and one already sent, stay as they are. Profile upgrade: `follow-ups-fitted`
- **A greeting by either of someone's names is right.** For a name with another in brackets, such as "Ottilie (Lark) Fennimore", your page's check took the bracketed name as the only one, called "Hi Ottilie" the wrong name and queued a rewrite; a greeting by the name before the brackets or the one inside them now passes, and a greeting to somebody else is still caught.
- **Steps on Claude's and LinkedIn's own screens match what they show today.** The setup script for the PDF tools opens from its own Setup script row, Auto can be greyed out for a chat's model, a new scheduled task may first offer Set up manually, and LinkedIn's InMail count is under Premium features.
- **A person's card in Contacts reads as one calm card.** Under a note, its facts are one quiet line, "290/300 · Waiting for their profile · Location not on record", with what each means behind its "?", instead of a line each.
- **A change you ask for with the pencil sits in one grey block under the note**, what you asked and then where it stands, with Stop Claude right beside it. It says "Starting in a moment" for half a minute at most, then "Waiting for Claude, asked at 10:42", never a clock running under "starting in a moment".
- **Asking one note's pencil about every note waiting for a profile does that for them all.** They all go on your page's reading list, that note is left as it is, and its card says so at once. Before, it was taken as a rewrite of that one note.
- **Your page takes Claude's updates when Claude's copy of it lacks one of its screens.** The update then wrote that screen with no version and the page refused all of it, so cards sat on "Putting it on your page"; Claude now reads your page's screens first in that case, then updates it.
- **A tap on your page reads only what changed, and what Claude saves after it is taken first time.** Each tap brought back every piece of work not finished, a follow-up untouched since the day before among them, and the saves after it could be refused until Claude typed in each record's number by hand. Every change to a piece of work now says when it was made, so only what changed is read; work Claude saved that never reached your page is read again before anything is pinned to it; and an update from a fresh copy no longer rewrites your Interviews screen with nothing in it changed (issue 217).
- **An interview's prep never shows "Say first" or "Open with" over empty lines.** A line of what to say first written as plain words or under another name than the engine's own was kept with no words, and no check looked for one, so a prep could open on blank bullets. The words are now read however they were written, a line with no words is refused in plain words when it is written and left out of a prep saved with one, and `live-check` names each part left with nothing to say first, which a chat writes again with `live --fill` alone, every other word of the prep kept as it was.
- **A Stop you press on your page is never lost, nor a draft you ask for there.** Where Claude's save of a tap never reached your page, the next time Claude found the tap done already and sent back only its answer: the page said "Stopping at its next step" while the work ran on, or "Queued" for a draft nobody would make. What the tap did now goes again with its answer, and the two always reach your page together.
- **Claude's work keeps its words readable.** "38 messages ready to send." stood a letter a line beside a card's buttons, and "Stopped" broke in two beside Try again; the buttons now take the line under the words when both do not fit, and a finished batch's bin is in its corner.
- **Your rules in Settings fit their card.** What you have taught it was drawn over 2,000px wide and cut off at the card's edge on every screen; each rule now ends with "..." at the edge and opens to the whole rule.
- **The weekly chart on Progress stays readable in a busy week.** A week of 400 messages drew 42 lines on its axis, their numbers on top of each other; the axis now steps by round numbers, five lines at most.
- **No line starts or ends with a dot between facts.** "· Applied 3 Nov" with nothing before it, "Interview · Supply Chain Analyst ·" over its prep's button, and a row's details starting with a dot under a name; a dot now goes with the words after it and is left out where a line breaks, and a day such as "Sun 20 Sept" is never split over two lines.
- **A row's button and its bin stay side by side.** At a tablet's width the bin dropped to a line of its own on To do's Messages to send and on a finished batch in Claude's work.
- **The Brief never cuts a step in half.** At a tablet's width Next three cut its third step through the middle, and a time from another zone ran under Coming up's calendar button; a step that does not fit now waits behind the panel's own button, as on every other panel, and the time wraps.
- **An interview's title says its day in words.** A round paused on a day read "Paused 2026-10-20 with ..." in Coming up and To do; it now reads "Paused Tue 20 Oct".
- **More stays beside a card's other buttons on a phone.** Under "Practise 3 questions" and "Read your prep" it stood alone on a line; the button before it now goes down with it.
- **Small controls are easy to hit on a computer.** The "?", a tip's Got it, Your profile's way back, the pencils, "Show all", Settings' choices and the Brief's rows were under 24px; each now reaches at least 24px, looking as before.
- **Small labels read clearly in the dark.** "You" over your own messages in Chat and the labels in an answer's box in your live prep were grey on rose, too faint to read easily; they are now in the main text colour.
- **Chat opens with its first words in sight.** On a phone it opened scrolled a little, its first words behind the header and its Refresh button; it is now as tall as the room under the header and opens at its top.
- **Names, dates and your page's address stay whole on a phone.** A file-name example in Settings and your page's address broke in the middle of a word, the File names row cut its example off, and Progress's dates broke over two lines; they now wrap only at underscores, slashes and dots, and a day stays on one line.
- **A Claude app that does not answer is said as that, never as "This page is private".** When the app showing your page did not answer for ten seconds, the page said it was private, or read only, inside your own app, and a tap said nothing was changed. It now says the page is taking too long to open, and a tap says it was not saved and to open the page again.
- **Wake Claude works however many taps are waiting.** With a few dozen taps left waiting while no chat answered, Wake Claude named every one in its ring, which Claude's comments refuse past 4 KiB, so nothing was sent, every time. A ring now names what fits, and Claude reads everything waiting from your page as before.

## [4.15.0] - 2026-11-11

### Changed

- **A full review of the whole app, every finding fixed: your page reads right everywhere, and nothing is held back for ever by accident.** Hundreds of fixes from two audits, a review of every screen, a cost review and real use, each listed below.

### Fixed

- **Interview records and the rules Claude learns from you are dated on your own day.** They used the computer's date, which in a cloud chat or on a laptop set to another time zone is a day off for hours of every day, so a rule could be dated tomorrow and the next interview round picked against the wrong day (final engine review, item 12).
- **A chat doing one job for your page no longer republishes the page after an update.** It asks the chat that answers your page to do it, so your open page is not reloaded by a chat nobody is watching (final engine review, item 11).
- **A job started on an older copy waits for your word about updates where you chose that.** Where you said "only update when I say", the chat doing a job no longer takes the update itself; it says the job waits until you choose to update (review of 2026-11-11).
- **Employer job boards are read by openroles 0.5.1.** A site's robots.txt is now obeyed in the two ways it could be misread (a file saved with a byte-order mark, a rule written with percent signs), one with a rule that cannot be read is taken as a no, a site that asks Claude to slow down is left alone until its pause is over, a Greenhouse or Gem job is placed where its own location says rather than at every office the employer tags, the same job listed on two pages of a board comes back once, and hidden text in a job's description is now flagged for every board, which it never was for Lever, Personio, Recruitee or Rippling, including text hidden by its size, its colour, its place off the page or its opacity, which stayed in the job unsaid.
- **A chat saves your work without being woken when the save ends.** Chats now save in a way that finishes on its own, and the instructions describe what the save actually does (audit E-7).
- **What you said about updates is read more carefully still, and you are asked once where an older version got it wrong.** "Don't ask me" now counts only when you are talking about updates, "no more asking" and "don't bother asking" mean updates come by themselves, and a setting that cannot be saved as you said is put back as it was. Where one of your earlier rules about updates disagrees with your setting, you are asked once which you want. Profile upgrade: updates-choice (audit SV-1, PD-5).
- **The cost a computer run reports is its own.** It counted everything the chat had ever done, and each of Claude's replies several times over, so a two-minute run could say about $23. It now counts that run's own replies, once each (audit CS-2).
- **Setting up says what each setting it recommends allows, and one number of questions.** The start-here guide says what choosing Auto and full network access let Claude do, names the desktop app for LinkedIn work with what you need, and your page's Brief gives the same count of setup questions as To do (audit U-16).
- **Saying something must be perfect, or that a chat is too long, is no longer taken as a reaction to a draft.** Each one held the chat for a turn to note it (audit D12).
- **Unsaved work is saved without holding the chat for a turn.** When a chat's turn ended with your work not yet saved, the chat was held for one more turn just to start the save. The save now starts by itself, and the chat is held only where it cannot (audit D11).
- **Saves leave less behind on GitHub.** Once a save is part of your search, the working copy it left on GitHub is tidied away, but only while it holds nothing newer, so later saves and page updates have less to look through (audit D14).
- **The day's first cloud chat checks which job sites it can reach once, not twice** (audit E-17).
- **Eleven names your own checks might use were retired, since nothing in the app used them any more**: `app_listen.grown_tokens`, `app_model.owed_button`, `app_page.code_files`, `brief.news_items`, `computer.memory_line`, `general_resume.for_contact_word`, `merge_state.first_written`, `render_application.strip_legal`, `text_screen.other_language_named`, `ats_boards.shown_text` (openroles now counts what a posting hid itself) and `computer.SETUP_CHAT` (the chat you set the computer up in is now known by the exact words you pasted, so no other chat is put away for looking like it). Each did nothing the app runs: a check of yours that used one is brought in line by itself after the update (audit CS-3, CS-4).
- **Setting up your page no longer goes round in a circle once.** Before your page existed, the update check said to start again to publish it, which the start was about to do anyway (audit E-15).
- **The morning brief starts a few seconds sooner.** Its set-up no longer asks for a package upgrade on every run when everything it needs is already there (audit E-12).
- **The maintainer's check before publishing the app keeps its files private.** Each run now uses a folder of its own, and the list of private names it checks against is kept in a folder only that user can read (audit SP-1).
- **Looking for an update says what it is doing and gives up on a silent connection.** The look could run for minutes saying nothing; it now says so at once and stops after a minute when the app cannot be reached (audit SV-8).
- **Extra copies of your own checks are cleared.** When two of your chats changed one of your own checks at once, an older version left a second copy beside it with a question nobody would answer, and the copies piled up. The next save keeps the later version and removes the copies and the questions (audit SV-7).
- **The app's own lint now covers its salary lookup too**, and two small faults it found there are fixed (audit SV-10).
- **The check before each save is quicker when one of your own checks fails.** It no longer starts a test process for every core of a large computer, and when some of your checks fail it runs only those again rather than all of them, one at a time; it says so when it cannot run them side by side (audit CS-1).
- **An update no longer waits on your own checks.** After an update, your own checks ran in full before the chat could go on, over a minute in a large copy. They now run on their own in the background, and when they change only the ones that failed are run again (audit D2).
- **A chat no longer starts twice after an update.** The start told the chat to run the update check and then, whenever the update changed how a chat starts (most do), to run the whole start again. The start now runs the check itself and, when it brings in an update, carries on from the new version at once (audit D1, D3, helper report H-2).
- **Saving your work takes fewer steps.** Each save left a chat four more steps to finish it on GitHub. The save now finishes itself wherever it can, and the steps are given only where it cannot. A chat can still be woken once when a save finishes; that is not fixed yet (audit D10; SV-6 and D13 remain).
- **The day's update check is one step at the start of a chat, not two.** The first of the two often did nothing; one now brings in your other chats' work and the app's update together (helper report H-3, audit D9).
- **A chat starts much faster when many of your chats have left work behind.** Each start looked at every chat's unsaved work twice, and at every time each of them had brought in your other chats' saves, so a start could run for minutes before saying anything. It now looks once, with a few quick reads per chat (helper report H-2).
- **An update can no longer stop your saves.** When a new version changed something one of your own checks used, so the check could not even start, every save stopped until the next version. Your work is now saved with those checks left out for that save while Claude brings them in line in the background, and if which ones cannot be told, all of them are left out for that one save (audit SV-3).
- **The app's own checks no longer depend on your update setting.** With updates set to come only when you say, one of the app's checks of the update failed in your copy, because it read your setting instead of the app's own example. It reads the example now, and a check runs those tests in a copy set to wait for your word (audit SV-4, SV-5).
- **A page update never runs on two versions of the app at once.** When bringing in what your other chats saved also brought in a newer version of the app, the page was drawn partly by the old code and partly by the new. It now starts again on the new version, once, before drawing anything (audit SV-1).
- **Saying how updates should come is written the way you said it.** "App updates come by themselves; never ask him again" was saved as "only when I say", the opposite, and an old note on a computer that agreed with your setting could be removed as if it disagreed. Each sentence is now read on its own, "never ask" is read as never asking, and the setting is read back from the file once it is written (audit SV-1, SV-2).
- **A question put another way finds its story.** "Tell me about a time you took something on without being asked" was not matched to the story you tagged "a time you took initiative", so its answer had no story behind it. A question's meaning is now matched as well as its words. (review R1-6)
- **Only someone who referred you shows as Referred by.** An interview booked through a recruiting coordinator said "Referred by" them on its card and its prep. Only a person who put you forward is named as your referrer now. (review R1-1)
- **Read your prep is a button in Coming up.** An interview's row there said "Prep ready" as a small underlined link, while To do called the same thing Read your prep. It is now a Read your prep button, and Prepare me is a button too. (UX review U-12)
- **A question to ask them fits your own role.** Interview preps suggested asking "Is there room to grow into more architectural or strategic decisions?", a software engineer's question, whatever the role. It now asks about "bigger, more strategic decisions", and no question to ask them has a slash in it ("development/project lifecycle") any more. (review R1-6)
- **An interview prep costs less of Claude's time to make.** Claude wrote the whole prep out again to add its words, about half of it what was already there. It now writes only the words, and they are put in their place for it. (audit E-11)
- **A qualification you do not hold is said once in your interview prep.** Its line said "Never claim" it, then "Do not claim it", then offered to draft an example of it. It now says once that you never claim it, with no example offered. (review R1-7)
- **Interview questions built from the posting read as a person would ask them.** A line of the posting was put after "your experience with", so a prep asked "Tell me about your experience with familiarity with dbt", "with Proficiency in SQL" or "with Excellent communication skills", and "What is your experience with Chartered procurement?" for a membership the posting asked for. They now read "your experience with dbt", "an example of your communication skills" and "Are you a member of CIPS?", and ordinary words such as inventory start small. Interviews still ahead are prepared again. (review R1-6)
- **An interview's prep is built for the round you were invited to.** What kind of round it is, given when the interview was booked ("a personal experience interview and a live Python exercise"), was used once and then forgotten, so a later rebuild of its prep fell back to a guess. It is now kept on the interview's record, every prep for that round is built from it, and a prep made before the kind of round changed is marked out of date so it is made again. (review R1-1)
- **Your page holds a note when your message log cannot be read.** The page's own check of the limit on people at one employer took an unreadable log as "not held". It now holds the note and says the log could not be read. (review of audit NW-17)
- **A change to your follow-up rule is followed at once.** A chat already running kept your old limit of messages with no reply after you changed it. It is read again as soon as your settings change, like the LinkedIn plan. (review of audit NW-30)
- **A message to an Open Profile past your limit is said like any other.** Logging one as an Open Profile message skipped the line that says it is past your limit of messages with no reply. It is said now. (review of audit NW-21)
- **An employer whose name sounds like an event is kept.** Bringing in your LinkedIn download left the employer blank for firms such as "Summit Partners". Only an event's own shape, such as "6th Annual ... | ..." or a name with a year, is turned away now. (review of audit NW-20)
- **Every guide now agrees that a reply loads no networking guide.** Three places still sent a reply to the long networking guide; they now say what the reply step does instead. (review of efficiency E-4)
- **Your own way of asking is never refused.** The check that stops a first note asking for a job read only some of your own wording, so the ask you set yourself could be refused, and a question about someone's plans ("anything exciting coming up on the roadmap?") was taken for a job ask. Both pass now. (review of U-17)
- **A note saying two rows are different people is read that way.** "Not a duplicate of …" in a contact's notes was read as "the same person", and another person's reply could then free up a follow-up. Only joining two rows as one person counts their messages together now. (review of audit NW-15)
- **A line you wrote yourself keeps its date.** Taking dates off the app's own "no more follow-ups" line also took the date off a line of yours that began the same way and carried a plan and a day of your own. Only the app's own line, as the app wrote it, is undated now. (review of audit NW-22)
- **Two referral asks that differ only in the name, the employer, the role and the link are caught.** The check that stops one message going to two people counted a role's title and the posting's link as words written for the reader. It no longer does, and a referral ask now takes a line about the role written for that person. (review of R1-9, audit NW-2)
- **An application that was already open when you put someone on hold leaves them on hold.** Someone waiting for a role came back to your list because of an application at their employer that was already there when the hold was made. Only one begun since lifts the hold, and an offer is called an offer. (review of R1-4)
- **Two different messages are never counted as one.** A connection note and a different first message after they accepted could be counted as one, which could offer a third message; and bringing in your LinkedIn download could give a reply you logged the words of a later, different reply. Both are kept apart now. (review of audit NW-3, NW-4)
- **The brief names the same people as a way in as everything else.** The morning brief kept its own list of who could help at an employer, counting every reply ever, and someone marked as not a way in. It now reads the one rule the jobs and the due list read. (audit NW-18)
- **A contact's next step reads plainly.** "Follow up if no reply (1 of 2 sent; your rule: 14 days, at most 2 with no reply)" was hard to read and could disagree with the count behind it. It now says, for example, "Sent 22 Oct, no reply yet: follow up after 14 days (one left), then stop", counted the way every list counts, and at your limit "No reply to 2 messages: leave it unless they write back". Older lines are rewritten by themselves. (audit DW-5)
- **A message log that cannot be read is said, never taken as "nobody waiting".** When your message log could not be read, the limit on people at one employer read it as empty, and every note went through. Saving notes and today's short list now stop and say the log could not be read. (audit NW-17)
- **A change of LinkedIn plan is followed at once.** A chat already running kept checking notes against the plan you had when it started, so after a change on your page a note could be sized for the wrong plan. The limits are read again as soon as your settings change. (audit NW-30)
- **A contact's notes are checked for pasted drafts.** Past drafts were pasted into some contacts' notes by hand, thousands of characters in one. Drafts already have their own place beside each person; the check of your contacts now names any notes that hold one, or have grown far past a note. (audit NW-31)
- **A LinkedIn limit the app never reads is pointed out, and taken out only if you say so.** A weekly or daily cap on connection requests written in your LinkedIn settings does nothing (the app keeps no such cap: LinkedIn says when its own is reached), and nothing said so. You are now asked once whether to take it out. Profile upgrade: linkedin-limits-ignored. (audit PD-10)
- **An old reply is no longer a way in.** Anyone who had ever replied made their employer a "warm route": a job there was marked "do not apply cold" and scored higher, even for a reply months old that nothing came of. A reply counts now while it is recent, while its record says what it is for, or whatever its age where a referral is under way or a call is booked. (audit NW-18)
- **A note past the usual number at an employer says the right numbers.** Where you allowed more people at one employer, saving a note there said "more than 2" whatever number you had given, and said it at exactly two. It now says how many with this one, the usual number and yours. (audit NW-27)
- **The limit on follow-ups to a person and the one on follow-ups to an application are kept apart.** They shared one name inside the app; nothing you see changes. (audit NW-29)
- **Someone kept on two rows is counted as one person.** Once one of the two rows was closed as the same person, a note under one and a follow-up under the other each read as the only message with no reply, so a third could be offered. Your limit now counts both rows' messages as one thread. (audit NW-15)
- **A message is checked against its limit when it is logged.** Long messages to an Open Profile were logged as follow-ups, over the length a follow-up keeps to, and nothing said so. A message to an Open Profile now logs as one of its own (it still counts as a message with no reply, toward your limit, like any follow-up), a follow-up over its length is said when it is logged, and the check of your contacts names the ones already logged. (audit NW-21, PD-19)
- **The list of what you owe leads with what is owed now.** It ran to hundreds of lines of replies owed for years, with the few current ones far down and "bd" never explained. What is owed now comes first, in working days, the old ones are one line (all of them on asking), and employer names that may be one come first instead of at the foot. (audit DW-4, PD-23)
- **Your LinkedIn download finds people under their employer's own name.** A contact whose employer was saved under an older form of its name was taken for someone else when the download was matched, and one import took an event's name for an employer. Matching now reads the employer's name as everything else does, an event is never an employer, and the check of your contacts names a saved form that has gone stale. (audit NW-20, PD-17)
- **One note sent to several people is not taken for one person kept twice.** The check of your contacts asked "one person in two rows?" whenever the same words went to two people on one day, four people with one first name at four employers among them. It asks now only where the two could be one person: the same surname, or one row with none, at the same employer, or one with none. (audit NW-19)
- **Your contacts' dates follow your own day, wherever the computer is.** Logging a message, a note on a contact, a follow-up's due day and the waits that hold an employer counted the computer's date, so a chat on a computer set to another time zone, or one running at the turn of the day, wrote a different day from another chat's. They all count your own day now. (audit NW-17)
- **Nobody at your limit of messages carries a date any more.** Some rows still said "If still silent by the date, close it" with a date, closed ones and old ones among them, and a date there can bring someone back as due. Every such row loses both by itself, and the check of your contacts names any that come back. Profile upgrade: stop-lines-undated. (audit NW-22, PD-18)
- **"Set aside" is only for someone nothing went to.** A contact who had been written to, or who had written, could be marked as set aside before anything went, and then sat on no list, a reply offering a time for a call among them. That is refused now, and the check of your contacts names any already like that so they can be put right. (audit NW-13, PD-15)
- **A reply costs less.** Drafting a reply loaded the whole guide to networking, about 72,000 characters, most of it about finding people and first notes. A reply now reads only what its own step prints: their message, the thread, the guidance and your own rules. (efficiency E-4)
- **A first note asks for a conversation, never a job.** To someone who could hire you, the app's own ask was "anything coming up", which reads as asking for a job, and its sample message offered a CV before anyone had replied. The ask is now a short chat about the work or a pointer to the right person, a resume is offered once they reply, and your own wording, where you have set it, still wins. (review U-17)
- **A closed conversation is never listed as due.** The list of what is owed at each employer showed people you had closed, or who had gone cold, with a due date and a next step, while the brief left them out. Closing someone now takes their next step and its date off, and the check of your contacts names any closed row still carrying a date. (audit NW-7, PD-14)
- **A note written for its reader is never refused as someone else's.** The check that stops a message which is another person's with the name and the employer swapped refused two first notes that shared your own recipe's set lines and differed in the line written for each reader. Only a draft that is the same but for the name, the employer and a word or two is refused now. (review R1-9)
- **A role you are already in for counts as a role posted.** Someone who offered to refer you stayed on hold, "until a role is posted", at an employer where you had applied or had an interview booked. Your own open application there now brings them back with the ask to put in a word for that role. (review R1-4)
- **Someone waiting for a role stays back on your list while the role is on it.** Once a role was posted at the employer of someone who offered to refer you, they came back to your list, then went on hold again as soon as a newer search was saved without that posting, though Jobs still showed it. They now stay while it is on your list. (review R1-3)
- **A message logged twice counts once.** A connection note logged as a request and again as a message, which your LinkedIn download lists twice, read as two messages with no reply, so the one follow-up your rule allows was withheld and the person read as "No more follow-ups". A follow-up logged from its draft and the download's copy of it as you sent it, edited, read as two as well. Each now counts once, the download adds no second copy (it gives the logged one the words and the day it went with), and anyone the double count stopped is given their follow-up back by itself. Profile upgrade: sends-counted-once. (audit NW-3, NW-4)
- **A connection request comes first on its day.** A request brought in from your LinkedIn download was placed after the reply to it that day, so the person read as not having answered yet, and the request counted as a message they owed an answer to. (audit NW-14)
- **A role you set aside comes back after about six months, unless you said never.** Setting a role aside kept it, and every later opening with that title at the employer, out for good, and the page said it "will not be shown again". It now holds for about six months (your own number of days if you set one) and for good only where your words said so ("never", "not at all", "for good"); words that only describe the role or what happened ("they never replied", "does not use Python at all") do not. One set aside with no day of its own counts from the day its job was first found, never from the last time a search saw it, and the ones you set aside before this update with no day are each held for about six months from the update, so they come back one by one, never all at once; one written with no day at all, as a check of your own might write one, holds nothing until it has a day (`excluded_date`). Profile upgrade: `set-asides-dated` When it ends, the role is shown once more, marked "You set a role like this aside on <day> (<your reason>): showing it again in case things changed". The page says the true end when you set one aside, and Your rules lists each, with its end and a bin, one kept without its own link among them. (audit rules: set aside)
- **The bins and Keep it in Your rules work.** Taking an employer you turned down, a kind of employer or a learned rule off from Your rules, or keeping one, came back "That is no longer on the page: look again", so nothing changed. Each now does what it says. (audit rules: lifting on the page)
- **How long a role you set aside holds is read when it is needed.** It was read once, when the app started a step, so a profile with no search settings yet could not set a role aside or list one at all, and a change to your number of days was missed until the next step. It is read each time now. (audit rules: set aside, read at start)
- **A job skipped as one you already applied to comes back once your record is put right.** The skip was kept for good by the job's link, even after the application's row was corrected. Each search now decides it from your applications as they stand. (audit rules: already applied)
- **A note you set aside for now comes back.** Set aside on a note said "no note to <name> for now", but kept them aside for good, and nothing on your page said so. It now holds as long as a role you set aside (about six months), is listed under Held back for now with the day and Look again now, and they are offered again with their note on that day; one you said never to stays set aside. Notes set aside before this update are each offered again about six months from it. Profile upgrade: `notes-aside-dated` (audit rules: a note set aside for now)
- **Something you taught Claude "for now" is asked about again.** A rule you gave Claude for now was kept and followed for good: nothing ever asked whether it still suited you. A month after you said it, it shows in Your rules with Still right? and Keep it, as your other rules for now do, and the bin takes it off. (audit rules: a learned rule for now)
- **A rule you set again after taking it off is listed at once.** Your rules hid a rule for up to two months after you took it off with its bin, so an employer turned down again, or a role set aside again, in that time was not listed. A bin now hides only the rule it was tapped on. (audit rules: lower)
- **Stop waiting records your own time.** Stop waiting under Held back for now marked the application with the computer's clock time beside your day, hours out on a computer set to another time zone. It is your own time now. (audit rules: lower)
- **The room Open it now makes ends by itself, and is shown.** Open it now kept a number of people for that employer for good, shown nowhere, and it held even over your own number raised since (5 for everyone, still 3 there). The room is now never less than your own number, ends once the people waiting there at the time have had their wait, and is listed in Your rules with the day it ends and a bin to take it back sooner. (audit rules: Open it now's number)
- **Open it now is always enough.** Where a note was already drafted for someone at the employer, the next note was still refused after the tap. The room it makes now counts the notes drafted there as well as the people waiting. (audit rules: lifting a hold)
- **A judgement taken back is never read as still there.** The employers judged against your bar were remembered by the moment their file last changed alone, so a change made in another chat in the same instant could be missed and an employer kept out. (audit rules: a stale cache)
- **What a search and your page hold back is counted on your own day.** On a computer set to another time zone than yours, a search lifted an employer's hold, counted an application's wait and dated a ruling by the computer's day, and your page decided Held back for now, when a role you set aside ends and what Jobs lists by the computer's day too, a day apart from yours. Both now count your own day. (audit NW-17, BT-6: two clocks, the search's and the page's side)
- **Every button under Held back for now lifts what it says.** Open it now, Stop waiting, Look again now, Write again and Show ideas now sent your words to Claude with nothing saying what to do with them, and for ideas paused after three No thanks there was nothing to do but wait. Each one now lifts its own hold at once and keeps your words, even where two holds say the same words (two people on hold called Sam, an employer both judged and with no team found); ending an interview process asks how it ended first. (audit rules: lifting a hold)
- **A job a rule left out comes back when the rule ends.** A job a search left out for one of your rules (an employer judged to clear none of your bar, one you turned down, one with no team for you) stayed under Set aside for good, with no reason, after the rule had ended: looked at again, taken off your list, or past its day. It now says which rule holds it while that rule holds, and is listed again once it ends. (audit rules: a rule's cut outlives the rule)
- **Held back for now no longer reads all your employer research to find a few lines.** Every time your page was brought up to date, each employer's research was read in full to find the few where a people search found no team. Only those are read now. (audit rules: lower)
- **Held back for now shows an employer a people search found no team at.** When a search for people found nobody for you at an employer, everyone there was held back until its review day with nothing on your page saying so. It is now listed with the day it is looked at again, and Look again now. Where your search's own list says the same of that employer, it is one line with the later day, and Look again now lifts both. An employer where a search for people found nobody who fits in your place, skipped for a month, is listed there too, and Look again now searches it again. (audit rules: no team found)
- **An employer Claude judged to clear none of your bar is looked at again after 90 days.** Claude's judgement that an employer clears none of pay, prestige or signal left out every job there and everyone who works there for good, with nothing on your page saying so. It now holds for 90 days from the day it was made, shows under Your rules, Held back for now, with the day and a way to look again now, and then the employer is judged again. A judgement with no day holds nothing. (audit rules: bar judgement)
- **Held back for now says the right day reads start again, wherever the computer is set.** After LinkedIn showed a check, a computer whose clock ran ahead of yours said reading profiles would start again a day after it really does. It now says the day, in your own time, when the computer's day ends, or "later today". (audit R1-8)
- **Reading profiles on your computer by itself says who it left out.** Each person it does not read (read already, written to, a request waiting, held back for their employer) is named on the job with the reason, and a reading counts as recent by your own day, not the computer's. (audit NW-8)
- **Your records are checked against each other by themselves.** Every contact whose profile was read takes the employer it names when their row has none, and a chat puts right what your tracker, documents, research and profile reads disagree about that it safely can (a letter its row does not name, a research file without its employer or under another name, a reading kept under a name its contact lacks), deleting nothing and inventing nothing. Profile upgrade: readings-linked. Profile upgrade: records-agree. (audit NW-28, NW-23, NW-32, PD-20, PD-26)
- **A cover letter ends with the close your rules require.** A letter whose last paragraph does not say where you are (the place this employer heard), or, where your status needs saying, your right to work, or that ends on "I would welcome the chance to discuss", is held back for a rewrite, before it can be sent. Letters not sent yet are checked again. (audit NW-25)
- **The reading gate no longer takes values it ignores.** What is left to send and the kind of page were accepted and thrown away by the check that says whether a profile may be read now; they are gone, so nothing works them out for nothing. (audit NW-33)
- **The tracker and your documents are checked against each other.** `python3 tools/record_drafts.py check` names a cover letter on disk that its application's row does not name, a resume or letter no row names, and a row naming a document that is not there; it moves and deletes nothing. (audit NW-23)
- **People with no employer recorded are shown, never passed by.** In the view of everything in flight by employer, contacts whose row names no employer are grouped under "Employer not recorded", with a line saying the checks made per employer cannot count them and that a read of their profile or the next LinkedIn download fills it; someone owed a reply there no longer disappears from it. (audit NW-6)
- **Your profile never ranks an outside file above itself unnoticed.** A line in your profile that calls a file other than your profile's own sources (an old resume, say) the source of your facts, or puts it first, is named by the profile check, since your candidate profile is where every fact comes from. (audit PD-4)
- **Research files that drift out of shape are named.** `python3 tools/company_research.py check` lists each employer file missing its employer, or, where it holds facts, the day it was fetched or its sources, and each named apart from its employer's key; nothing is renamed or changed. (audit NW-32)
- **A profile read is linked to its contact.** A contact with no employer recorded takes the one their profile names as current when it is read, and `reading.py unlinked` names every reading no contact holds (a read for an interview, or one kept under a different name), with the contact it may belong to; nothing is moved or deleted. (audit NW-28)
- **One check decides who is shown to you for a message, with your own rules in it.** "Nobody written to in the last N days" is now a setting the app's own check reads (`QUIET_AFTER_SEND_DAYS` in your networking settings; unset, nothing changes), so a script of your own that knew less (a name alone, no holds, no profile addresses, no limit per employer) is no longer needed. Where your instructions still run one, it is pointed back at the app's check. Profile upgrade: one-surface-check. (audit NW-16)
- **A difference your profile explains is no longer called a contradiction.** A contract's longer notice written beside the line saying it holds with one employer only, and that every other employer hears the shorter one, is read as meant and no longer becomes a To do card; a second notice period nothing explains is still named. (helper report H-7)
- **A profile read wrong can be read again without opening it twice.** The page text a read was made from is kept beside its reading, and `reading.py reparse <id>` reads it again with the current reader, keeping what was found elsewhere and the day it was read. A reading made before pages were kept can be read once more with `--fix` while the person is not closed. (audit NW-11)
- **A note rests only on what the person posted themselves.** On a profile's activity, a post headed by somebody else's name, a post they only liked or celebrated, and a post with no date are no longer kept as theirs; a repost is shown as a repost but never grounds a note or decides whether to write to them, since its words are its author's. (audit NW-10)
- **Today's reading list says who it left out.** Someone already written to, closed or read on an earlier day is named with the reason when they are not added, instead of disappearing from the list without a word. (audit NW-12)
- **A contact still at their employer is never read as having moved on.** When LinkedIn groups several roles under one employer, a title with commas in it ("Director, Data, AI and Analytics"), a line saying only "Hybrid" or "On-site", or the place written once for the whole group no longer turns a role's title into the employer. The group's place is each role's place, and an employer that reads like a job title keeps the person with a caution to check, never a skip. (audit NW-1)
- **Commands your own notes tell Claude to run are checked.** A note named a command that, as written, only showed what it would do and saved nothing. Each command your notes name is now checked: that it exists, and that it saves when the note means it to. Profile upgrade: `profile-commands` (audit PD-9)
- **The morning brief starts sooner.** It set up its tools every morning even when they were ready, after the update check rather than beside it. It now checks they are ready in a moment, after the update check (so anything an update needs is set up too), and sets them up only when they are not. (audit BT-8; second audit B4)
- **One-off check-ins that already ran are cleaned away too.** The list of your scheduled tasks left out those that had run, so they piled up unseen. The daily tidy-up now sees them and takes the app's own away a week after they ran. (second audit B9)
- **The brief's news tells each story once.** The same news from two publishers came as two items, an employer was searched twice, and the searches ran far past their number. Now one story is one item, each employer is searched once, and only the searches the brief gives count. (second audit B6)
- **A chat that cannot start more chats knows it from the start.** Each chat looking after your page starts the next, one level deeper, and past a limit that is refused; the app found out only when it was refused. It now reads the depth when the chat starts and plans for it at once. (second audit A9)
- **Asking for a fresh chat to look after your page is quick.** "Hand over to a fresh chat" took many steps on a long, costly chat. It is now one step that starts the fresh chat, gives it your page and puts the old one away once its work is saved. (second audit A7)
- **Changes an older chat could not save are shown on your page.** When a chat that had handed your page on could not save its last changes after two tries, nothing told you. A card in To do now says so and how to save them, and goes by itself once they are saved. (audit HC-3)
- **The morning brief starts with the same command as every chat.** Its own instructions named another start than the one every chat is told to run first, so a run that followed the general rule spent minutes on a start meant for a person's chat. That one command now knows a brief's run and does the brief's start. (second audit B11)
- **A quiet morning no longer starts a new chat to look after your page.** The morning brief started a fresh one every new day, a few minutes' start each time, even with nothing waiting. It now does so when something you asked for waits unanswered, or on a new day when you used your page in the last two days; on a quiet stretch your next tap does it. (second audit B5)
- **A chat that starts its fresh replacement steps aside at once.** It went on listening to your page until its next check, and each tap or note woke it at a cost. It now hands your page over as soon as the new chat is made. (second audit A7)
- **The day's tidy-up of old chats runs once a day, whichever chat runs it.** It was remembered only where it ran, so a chat starting afresh ran it again the same day. It is now marked on your page. (second audit D5, E4)
- **Your morning brief costs less.** Its chat kept every morning's history, and each run paid for all of it again, several times what a fresh chat costs. Once that history has grown long, the brief now moves itself to a fresh chat of its own. (audit BT-2; second audit B3, B12)
- **Handing your page to a fresh chat is quicker and cheaper.** Right after a hand-over, the chat that took over had to copy out every chat and scheduled task you have, about eighty of them, to put the old one away. It now looks at the old chat alone, and leaves it to put itself away once its work is saved (only it can tell), stepping in only after a day of quiet. (H-4; second audit A1, A6)
- **Your brief's time is said one way.** Where your own notes give the brief another time than it really runs at, the brief now asks you once which you want. (audit BT-7; second audit B10)
- **A morning brief counts as come only once it is saved.** The check that tells you a brief did not come looked for the day's brief in the folder, so one written and never saved passed. It now looks at your saved copy. (audit BT-12)
- **The brief's cost estimate measures the brief as it runs today.** Its model of a run was from an older version of the brief, so its figures said nothing about today's cost. (efficiency audit E-14)
- **The morning brief reads only your recent taps on the page.** Each brief read every tap you ever made on your page, and its record, before starting, though all but the newest had long been done. It now reads from just before the last brief. (efficiency audit E-5)
- **Your morning brief stays in the chat made for it.** Where the brief's own chat was not written down the way the app reads it, or a list of your chats left it out, the brief was moved to a new chat about once a day, leaving an old task behind each time. The chat made for the brief is now written down as its own, whatever it is called, an older set-up of your tasks is brought up to date by itself, a chat missing from a list is looked up before it counts as gone, and the check of your scheduled tasks says when the brief runs in a chat it does not know. Profile upgrade: `brief-own-chat` (audit BT-1, PD-7; second audit B1, B8)
- **A chat put away by hand, or by itself, is remembered as put away.** Only the chats the daily tidy-up put away were remembered, so after a chat put itself away the tidy-up kept coming back every half hour that day, and Undo could not bring that chat back. Every chat of the app's found put away is now remembered, with its name. (second audit A2, A5)
- **You can keep talking in a chat that has handed your page on.** Once a chat passed your page to a fresh one, anything you typed there was met with that chat putting itself away. It now answers you as any chat does; only the page's own calls and notifications get the short reply. (second audit A8)
- **A chat on your computer is put away only once it says it has finished.** The tidy-up on your computer put away a chat whose state it could not read, so one waiting for your answer or for a permission could go. Now only a chat that says it has finished is put away. (audit HC-2)
- **A finished job's chat is put away after one fresh look at your page.** Where your page no longer held that job, the chat that looks after the page was asked to read it again and again, and the chat stayed open. One fresh read now settles it. (audit HC-1)
- **Old follow-up lists are put aside.** Each brief writes a list of follow-ups, and only the newest two are ever read again, but every older one stayed in your network folder. Older ones now go into an "old" folder inside it, kept. (audit HC-4)
- **Old scheduled tasks are cleaned away.** Each time your morning brief moved to a new chat its old task was turned off and kept for good, so a dozen piled up, and test check-ins that could never run stayed on and failed every time. The daily tidy-up now deletes an old brief task once it has been off for a week, and turns off a one-off task a day past its time and any task that can no longer open its chat. Only this copy's own tasks are ever touched: never one of yours, of another project or of another copy of your job search. (audit BT-9, H-5)
- **The morning brief keeps how long each part of its start took.** One start took over five minutes and nothing said which part; each part's time is now kept with the day's record of the start, and the brief's output is read whole, never cut short. (audit BT-8)
- **The old chat that looked after your page is tidied away even when the list of chats is cut short.** Right after a new chat took your page over, the tidy-up could say there was nothing to tidy while the old one was still open, because it judged only the chats it was handed. It now always looks at the chat it took over from, and says when it keeps it for a while. (H-1)
- **A morning brief follows the newest instructions the same day an update brings them.** The brief read its instructions before taking the day's update, so an update that changed them was followed only the next morning. It now reads them again at once when the update changed them. (audit BT-11)
- **A chat already put away is never put away again.** When the new chat looking after your page tidied an old one away first, the old one's own attempt hung for nearly two minutes. Every chat now looks first, and one already put away counts as done. (H-8)
- **Your brief's chat ends on your brief.** When the brief put a new version of your page up, its chat started listening to the page, so your taps there woke it during the day, each time at a cost, and it replied "Nothing to do here" under your brief. It now stops listening as soon as the page is up to date, and never answers the page. (audit BT-3, BT-10)
- **A chat that handed your page on never says its last save has ended while it is still going.** Its wait said the save was over even when it had only run out of time, so a stuck save started again and again. It now says it is still saving, and after two saves that never arrived it stops trying and leaves the chat as it is, so nothing in it is lost. (audit HC-3)
- **A step your own rules say every brief runs is run by the brief itself.** Your profile can say every brief does something of yours first, such as setting aside jobs found over a week ago, but nothing ran it: the brief only does what its own command does. Such a step is now listed in your settings and run by every brief before it gathers, on the brief's own day, and a rule you already wrote is picked up by itself. Profile upgrade: `brief-own-steps` (audit BT-4)
- **The brief's news searches name your city and ask for this week's news.** A place written as "Toronto, ON" gave the searches "ON", and searches early in a month carried no time words, so they found job boards and pages that never change instead of news. They now name the city where the last part is a province or state, and ask for this week's news or the announcements of the employers you are in touch with. (audit BT-5)
- **Your morning brief counts your own day, and never writes over a brief already saved.** A brief run late at night or as a test took the computer's day in some steps and yours in others, and wrote over the day before's brief and follow-ups after they were saved. It now takes your day once, at its start, for every step, and a second run for a day whose brief already came writes nothing over it. (audit BT-6)
- **No false warning before a page update.** A second read of your page on the same day no longer makes Claude think its version numbers were not kept: the copy it keeps of your page carries them too. (review of PE-2)
- **Nobody's profile is read twice.** A chat on your computer that is asked to read someone your page already has waiting to be read now takes that work over first, so the waiting work never reads them again. (review of CC-19)
- **Asking a command how it is used changes nothing.** Asking two of Claude's own commands for their help recorded a reminder and a daily upkeep with nothing behind them, and rewrote a list the app keeps; asking for help now only shows it (engine review 10).
- **A chat you write in saves without a wasted turn.** The steps for a chat you write in, and the line shown when a save is staged, still said to save in a way whose end woke the chat for a whole turn; they now say to save the way that finishes on its own (engine review 9).
- **A chat still working on a second job is never put away.** A chat that reported one job while it waited on an approval part way through another could be tidied away mid-job. It is now kept until all its work has ended (engine review 8).
- **Saves made on your computer reach your copy on GitHub when Claude answers your page there.** A save on your computer waited for a chat in the cloud to finish it, and when the chat looking after your page was on your computer too, nothing ever did unless a brief ran. That chat now finishes its saves itself, checked the same way (engine review 7).
- **Work Claude does on your computer starts from everything already saved.** A chat started on your computer for one job worked from your folder as it was at its last save there, so someone another chat had just written to could be suggested again. It now brings in what other chats saved before it begins (engine review 6).
- **A lower number of people at one employer is kept as you said it.** Telling Claude you want just one person written to at an employer was confirmed and then ignored, so a second message there was still drafted. Your own number for an employer is now followed, lower ones included; only the room Open it now makes is never below your usual number (engine review 5).
- **An interview prep made again because the rounds changed starts fresh.** Each change to an interview's rounds counted as one of your Try agains, so a prep that stopped once was marked as having stopped twice, and its card could say "Tap Try again" with no button to tap. Remaking it is now a fresh start, and a card only says Tap Try again where the button is (engine review 4).
- **The day's update check waits its turn behind a save.** A chat that checked for updates while another save was still running could bring in new work under it, so the save checked one set of files and saved another. It now leaves the check for next time while a save is running (engine review 3).
- **A job Claude stopped drafting because you cannot take it stays off Jobs.** One stopped because it needs a degree you do not have, is somewhere you cannot work or pays below your floor came back on Jobs at the next page update. It is now set aside like a job you set aside yourself, for that one posting: it shows under Held back for now with the day it comes back, and Look again now brings it back at once (engine review 2).
- **A read held back for work waiting on your page is never held back for good.** The chat that took that work over was still told to wait, and once the work had finished every later read of that person was refused; now the chat doing the work reads them, and finished work holds nothing back (engine review 1).
- **Try again starts clean.** Trying a job again, stopping one, or a job ended because it stopped twice now clears everything left from its last try (the chat that ran it, a question it asked, its error) the same way everywhere. (review of the work-item changes)
- **A job's chat that asked you something is tidied away.** Once a job stops on a question for you, its chat counts as finished, so the tidy-up puts it away; a fresh chat carries on after your answer. (review of second audit C2)
- **A double tap on an answer sends it once.** Two quick taps on an answer chip wrote the answer twice, and Claude's next save to that work was then refused once. (review of PE-5)
- **Progress starts with what you did this week.** Its line, and the Brief's numbers, now lead with this week's applications and messages sent; how far applications got says what is usual beside it, and what Claude sees is said as a next step, such as practising interviews. (UX review U-7)
- **Your own follow-ups are ready, never overdue.** A follow-up, a note or a message you set a day for now says "Ready to send" (or "Ready to do") once its day has come, and a list says "7 to send", never "0 of 7 done". Only a date someone else set, such as a test to sit or a day to choose for an interview, or the day an offer needs your answer, is called overdue; an application's card says "Follow-up ready". (UX review U-6)
- **Plan a time for your To do lists.** A list card in To do (follow-ups, messages to send) now has Plan a time: choose a day and a time, and it goes in your calendar the way interviews do, with nothing sent. (UX review U-18)
- **A page update that could be refused says so first.** Where Claude's read of your page did not keep the page's own version numbers (a chat started outside your copy's folder), bringing the page up to date now says so first, with what puts it right, instead of being refused in silence. (audit PE-2)
- **A job is not called stopped too soon.** For the first half hour after the chat running a job of its own (or work you began in a chat) goes quiet, its card now says "Waiting for its chat", as Claude waits that long before starting it again, and only then "May have stopped". (audit PE-12)
- **A read on your computer that stopped for good offers Try again from the computer too.** Claude on your computer now ends such a read before it looks for new work, so its card says so even when no other chat is open. (audit PE-4)
- **Mending your own checks after an update is done apart too.** The helper that brings your own checks in line after an update now works apart from everything else, as the other improvements do, so nothing is saved half done. (second audit C5)
- **A name your own checks might have used was retired**: `app.data_current`, which nothing called. A start brings your page up to date through what Claude keeps of it, so a page already current costs only a small read. (second audit D4)
- **Reading your page no longer rewrites everything it read.** The page's version numbers from each read are now kept in one small list, instead of writing every saved piece of the page again, about 4 MB each start. (second audit D15)
- **The line at the head of Jobs adds up to its tab.** It now says, for example, "5 to apply to: 2 ready, 1 waiting on you, 1 being made, 1 to look at.", the same total as the To apply tab, where it listed four numbers that added up to nothing on screen; a draft is ready only when nothing waits on it, being made only while Claude is making it, and a job that asks you something is waiting on you, said once. (UX review U-9)
- **Signing in to LinkedIn on your computer is enough.** As soon as Claude on your computer sees LinkedIn signed in, every job waiting on that sign-in carries on by itself, with nothing to tap on your page. (audit CC-3)
- **Your page never shows half an update.** Each part of the page and its pieces now go up together, and the page's own note of what it holds goes last, so a refused update can no longer leave People half new and half old. (audit PE-9)
- **One line over Claude's work when jobs have gone quiet.** Where jobs have had no word from Claude for a while, one line over Claude's work now counts them, says what happens to each (started again, ended with Try again, or sent again with your next tap), and stops them all in one tap, instead of each card saying it on its own. (audit PE-4)
- **A job that stopped for good offers Try again without waiting for Claude's helper.** Any chat that brings your page up to date now ends a job that stopped part way twice, or that you asked to stop, so its card offers Try again instead of saying it may have stopped for hours. (audit PE-4)
- **A note you put on hold says it is on hold.** A first note waiting on someone's profile and held on their record now says its hold and until when, never that Claude reads their profile by itself. (audit DW-2)
- **A draft Claude is making again says what was found, not that it needs you.** Its line now reads, for example, "The CV runs to a second page by two lines: Claude makes it again next.", and one not made yet says it is made next. (UX review U-19)
- **Work in a chat is called stopped after the same wait every time.** Work a chat runs for you now counts as stopped half an hour after its last word or its time ran out, whichever way it was started, never sooner for some and later for others. (audit PE-12)
- **An interview prep you stopped stays stopped.** A prep is now judged out of date by when its files were saved, not by when they landed on the computer, so bringing in an update no longer queues preps again, and one you stopped is never started again by itself. (audit PE-3)
- **Improvements to your search show their progress and end on your page.** The helper that applies them now moves its card with Claude's own commands, works apart from everything else so nothing is saved half done, and once it ends your page is brought up to date. (second audit C5)
- **One approval, not two, when a finished job's work needs saving.** The job's chat is still asked once to save its work, and now sends nothing back: the next tidy-up finds the work saved, or says on its card that it was lost, with Try again. (second audit C3)
- **A job's chat no longer reads your whole page before it starts.** Each chat started for a job, on your computer too, now reads only the job list when it begins, and the page itself only once, when it puts its result on your page. About 4 MB less each time. (second audit C4)
- **Waiting work says when it starts.** A card waiting for Claude now says that Claude's helper for your page starts it when it next answers, or your next brief starts one, and what starts it now where the page has a button for it, where it said only that Claude starts it when it next looks at the page. (UX review U-15)
- **The tidy-up knows which chat did each job.** A finished job's own chat is now put away once its job is done, and any work it left unsaved is looked for, where the job used to be counted to the chat that started it. (second audit C2)
- **A job that pauses is never run twice.** A job's own chat now says on the job that it runs it, so Claude checks on that chat before starting the job again, keeps it going while it works or waits on you, and refuses a second chat started for the same job. (second audit C1)
- **The page says what LinkedIn's rules are before Claude reads profiles for you.** Where you let Claude read LinkedIn profiles, and in Settings beside it, one plain line now says LinkedIn's rules do not allow automated tools and it can limit an account it thinks uses one. Reading stays on as before. (UX review U-1)
- **Any chat can call off work nobody is doing.** Work waiting on you (such as a LinkedIn sign-in no longer needed) and work whose chat went quiet can now be called off by Claude in any chat, with the reason on its card, not only by your own Stop. Work a chat is doing right now is still that chat's. (audit PE-6)
- **A start reads your page once.** A chat that started on a day with an update read everything on your page twice, about 4 MB, once after the update and again after the improvements. The second read now takes only what changed since the first. (helper chat H-6)
- **Only work a chat holds shows its progress.** A progress note on work that was waiting for you, or still in the queue, made it look running with no chat behind it, so another chat could pick it up later and do it again. It is now refused until a chat takes the work on. (audit PE-1)
- **Saying it in the chat is enough.** When you tell a chat you have signed in to LinkedIn, or ask it to do there and then what your page has waiting ("just read them here"), it takes that work over at once, so the page stops waiting on you and nothing is done twice. (audit CC-3, CC-19)
- **An answer leaves no question behind.** Answering a card on your page, or signing in to LinkedIn on your computer, now clears the question from the work in one way everywhere, so work back with Claude never still looks as if it waits on you, and a tap on a card drawn before its work finished changes nothing. (audit PE-11, PE-5)
- **Old chats are tidied once a day, whichever chat starts.** A chat starting fresh tidied the old chats again even when another had done it that morning; the day's tidy is now noted on your page. (audit 2D-5)
- **Your page holds each thing you taught Claude once.** Every rule you taught it was kept on the page twice, which made the page bigger to read and to update. (audit 2D-7)
- **An update of your page writes only what changed.** A long list on it, such as your contacts, is kept in pieces that each hold their own people, so one person's change rewrites one piece, not the whole list; and a list's pieces written at different times now always join up again, a list that lost a piece included. Until your page is put up again with its new code, it is sent its pieces the way its old code reads them, so nothing on it goes blank in between. (audit 2D-6)
- **Your page is brought up to date much faster.** Checking each employer against your lists, reading each job's pay and counting each document's pages no longer start from scratch every time, and a call prep is checked only for the names it holds. (audit 2D-8)
- **Claude writes less to update your page.** The folder each update is written from now has a short name, so the address it types out for every piece of the page is shorter. The app picks the name itself, a new one each time and one for each job, so a tap or a job is never mistaken for the one before it. (audit E-18)
- **Each tap on your page costs Claude less reading.** The instructions Claude follows for your page are in parts, and a tap reads only the parts it needs: about 22,000 characters for most taps against 50,500 before, and several taps of one kind answered together read their instructions once. (audit E-3)
- **Updating your page costs Claude about half the reading it did.** Its code is cut into smaller pieces that each change on their own, so an update reads only the pieces it changed, and the page itself is read once however many times it is published; as its code grows, the pieces get bigger rather than more than a page can hold. (audit E-1)
- **Starting a big job for you costs Claude far less writing.** The chat that answers your page used to write out every step of a job (a draft, a search, an interview prep) to start the chat that does it; it now writes a few lines, and that chat looks up its own steps, taking the newest version first where its copy is older. (audit E-8)
- **Claude no longer copies out every record's number after reading your page.** It did so after every read, though the app already keeps them; now it is asked only in a chat that started before the app could, which a job's chat checks before it writes anything. (audit E-6)
- **Each tap on your page costs Claude one step fewer.** The chat that answers your page no longer asks again to hear your taps on every one, and closes the tap it came for each time and the other open ones at most every few hours, so the blue dot on Claude's comments button still clears. (audit E-9)
- **A job LinkedIn lists as a contract is asked about before it is drafted.** When a posting never says how the job is held but LinkedIn lists it as a contract, temporary or an internship, Claude now asks whether you still want it, as it does when the posting says so itself, and says where it read it. (from ai-job-search; UP-10)
- **A page a site refused at first is fetched again only where that site allows it, and read as you would see it.** When an employer's page or a posting refused the first try, Claude tried again in a way that followed the site on to other sites without asking each one whether it allows this, and read words the page hides from its readers as part of it. Every address is asked now, only what a reader sees is kept, and a page is read in the alphabet it says it uses. (from ai-job-search; UP-7)
- **A web address with square brackets or braces in it is fetched as it is written.** A link such as a careers page's `?tags[]=data` could never be fetched for research, a job check or the market brief, and a site that sent Claude on to such an address had several pages fetched at once in its place, without each being asked first. (UP-7)
- **A page cut off before its end, or too large to read, is no longer read as the page.** Research on an employer read what had arrived of a page the connection dropped, and a page over 4 MB came back as a short error message read as the page itself; both are now said as pages that could not be read. (UP-7)
- **On a Windows computer using Windows' own curl, an employer's pages can be fetched.** That curl cannot unpack a compressed answer, and Claude asked for one on every page, so every fetch for research, the market brief and a page a site refused at first failed there. It is asked for now only where curl can unpack it. (from ai-job-search #759; UP-7)
- **The weekly look at the project this app grew from reads it at its new home.** That project moved to a new address, and the old one only forwards there. (from ai-job-search; UP-6)
- **A salary file saved from Notepad or a spreadsheet is read.** One saved with a hidden marker at its start was refused as broken, so the salary comparison was skipped. (from ai-job-search; UP-5)
- **The weekly look at the project this app grew from shows only what is new there.** The app starts a fresh history, so the report counted every change that project ever made and filed each file it added since as one the app had removed. It now counts from the version the app was made from, and a new file there is listed for review. (from ai-job-search; UP-4)
- **A C# job is no longer taken for the C++ job at the same employer.** Job titles were compared without their "+" and "#", so C++, C# and C roles read as one: applying to one, or ruling one out, held the others back, and a new one was aged as the one seen weeks before. They are three roles now. (from ai-job-search; UP-3)
- **A requirement written with a see-through background is read as part of the job.** Text pasted into a job board from a word processor carries a style such as a transparent background, and the search took it for hidden text and left it out of the posting, requirements included, before scoring it. Only text a reader truly cannot see is left out now. (from ai-job-search; UP-2)
- **Checking a resume can no longer write over a file elsewhere on your computer.** The check a chat runs on every resume without asking you could save the resume's text to any file it was given, overwriting what was there; it now saves only a text file beside the resume or letter. A second tool that could do the same is no longer run without asking first, and the resume steps no longer have Claude run it by hand, so checking a resume never stops to ask you. (from ai-job-search; UP-1)
- **The Brief's bell and pencil stay beside the greeting on a phone.** (design)
- **A screen's buttons beside its summary line up with it** on a computer, instead of sitting a little below the words. (design)
- **Your profile's Change is a button, and what is still to fill in sits at the card's edge.** (design, U-12)
- **On a phone the page is drawn at full size.** Text was drawn at 85%, so most words were about 12 pixels; it is now the page's own size, with less padding round cards, buttons and the Brief's panels so a screen still holds as much, a To do card's Later or trash in its corner, and a job's last detail kept beside "Why". "Smaller" in Settings gives the old size back. (design, U-2)
- **The Brief's lines read normally at a larger text size.** A line that wraps on a phone now starts at the left instead of centring itself, and an interview's day stays inside its line instead of squeezing it into a narrow column. (design, U-20)
- **The time beside a button says whose time it is.** "38 min" beside Find jobs read like a wait; it now says "38 min of Claude", the share of your Claude allowance the button uses. (design, U-11)
- **The dot by the page's name no longer relies on colour.** While Claude is not listening, or the page is still connecting, it is a ring rather than a filled dot, so the difference shows without telling green from amber. (design, U-10)
- **Progress shows your weeks.** The "Each week" card opens on its chart instead of looking empty, and its folds show the arrow that says they open and close. (design, U-13)
- **Buttons look like buttons.** "Got it" on a tip and "Add all to your calendar" were underlined words; they are now buttons like every other. (design, U-12)
- **Jobs reads tighter.** A draft's lines are as close together as a job's, a job's pencil no longer drops onto a line of its own on a phone, and on a computer "1 closed" and "1 set aside" under the list read as one block. (design)
- **"Later" says later.** On To do, a card you can only put off now says "Later" with a clock instead of showing the trash, so the trash always means something goes. (design, U-8)
- **A list of people in To do reads across.** On a computer each person in "Messages to send" is one line, their name and where things stand side by side, with their button beside them rather than at the far edge of the screen. (design, U-14)
- **Claude's work is a line shorter a card.** Stop Claude sits at the end of the line that says how long the work has taken, a long title is no longer squeezed beside its state, and Close and Hide are buttons on the title's own line. (design, U-12)
- **Coming up reads at a glance.** Each booking's kind and whether its prep is ready now share one line under its title, a phone no longer gives every line its own band of space, the pencil, calendar and trash line up down the list, and "Add the time" is a button that no longer breaks over two lines. (design, U-12, U-14)
- **A message to send uses the whole card.** Copy and the pencil now sit at the end of the message's own heading line instead of inside the words, so a note on a phone no longer starts three words a line, and on a phone the message runs the card's full width rather than indented under the person's initial. (design, U-3)
- **An interview prep asks about a skill where your work is tested.** In a sitting with a personal story and a technical round, questions such as "What is your experience with SAP?" or one about a certificate sat in the story part, which is one story told in depth. They now go to the technical part, or with the rest of your experience where there is none. A line from the posting also reads properly inside a question ("your experience with demand forecasting", while Python or Power BI keep their capitals), and a part's name inside a sentence starts small. Interviews still ahead are prepared again the next time you update.
- **People on hold are a group of their own in Contacts, and no longer look like work to do.** Anyone on hold is at the foot of the list under one folded line, "On hold: 2, waiting for a role to be posted", each card saying why and until when, with any draft folded away and Send it anyway inside it. They are not counted in "to send" or "need you", are not in To do or on the Brief, and come back to the list by themselves when the hold ends. Before, they sat among the people to act on with the draft open and a "Talking" label, and a follow-up to someone on hold until a later day still showed as due.
- **A referral ask is written for its role and its reader, never before there is a role.** Someone who offered to refer you once a role comes up now waits on hold with no draft on their card. When a role is posted at their employer they come back with "Draft the referral ask", written then for that role from what they said. Before, Claude's follow-up on their offer was one message for everyone, so two cards carried the same words but for the name and the employer. A draft that is another person's with the name and the employer swapped is refused now. Drafts already written that way are set aside, kept, and their people put on hold until a role is posted. Profile upgrade: `drafts-before-a-role`
- **Reading people's profiles counts your own day, wherever the computer is set.** On a computer whose clock sits in another time zone than yours, a profile read was saved under the computer's day and today's short list kept under yours, so someone just read was offered to read again and a read could be refused as not on today's list. A read is now dated on your own day.
- **Old conversations are tidied on your own day.** The checks that close a conversation gone cold and date a follow-up counted the computer's day, which in a far time zone is a day off from yours. They count your own day now, as the rest of the app does.
- **Find people on your computer is the whole job.** The chat on your computer now finds the people, reads each one's profile in Claude's browser there and writes every note from what it read, in one go. Before, it found them, wrote every note to wait on a read and stopped, and a second chat on your computer started later to read the profiles and write the notes again. A chat you open yourself on your computer does the same with a run waiting on your page, where it used to hand it to a helper with no browser that read nobody, and it takes work waiting for your computer itself, where your page could say your computer was off while that chat sat open on it.
- **Finding people asked for in a cloud chat runs on your computer.** While your computer is ready, a cloud chat asked to find people sends the run there, where Claude can read each profile, and says so in one line. Before, the cloud chat did it itself and could read nobody's profile.
- **A LinkedIn sign-out no longer stops the job.** When the chat on your computer finds LinkedIn signed out, it opens LinkedIn's sign-in page in Claude's browser, shows Sign in to LinkedIn on your page, and looks again by itself for a quarter of an hour, carrying on the moment you are signed in. Before, it stopped at once and its chat was put away, and signing in straight after started nothing for half an hour.
- **Claude reaches your computer through Remote Control again when it has to.** Where the chat that starts chats on your computer could not be made, a folder your computer offers or its browser lent to a cloud chat was never tried, and the work waited.
- **Booking an interview no longer starts a second prep for it.** When a booking made an interview's prep out of date while a prep for it was already waiting or being built, the page queued another, and a second chat would have built the same pack. A prep already on its way for that interview, whoever asked for it, now holds the redo back.

- **Your Brief lists every job it has room for in Safari.** Its panels share the room their rows give in turns now, the ones you need most first. Before, one panel took all the room it could before the next one had a turn, so in Safari Coming up took an extra row and Jobs showed four where six fit.
- **A reply you have just had drafted shows on that person's card straight away.** When Claude drafted it in one chat, the page's helper, working from your last save, could put the old draft back on their card until the new one was saved. The new draft now stays on the card while it is being saved.
- **A name you search for in Contacts is always found.** With a filter on, someone whose name matched could vanish from the search with nothing saying why, which made a contact with no employer look missing. The list now says "1 more hidden by your filter", with Show them, and someone with no employer is named by their name alone.
- **A message Claude decided to hold is no longer offered as ready to send.** Its card showed Copy and I sent it while the line under it said it was held. It now says it is on hold, why, and when Claude looks again, with Send it anyway; the hold goes on that person's record, so To do and the brief agree.
- **Old page helpers no longer pile up in your list of chats.** One small chat of its own, "Job search: starts chats on your computer", now holds the approval Claude needs to start chats on your computer, and does nothing else. Before, the page's helper held it, and a chat with that approval can never be put away, by itself or any other chat, so every daily hand-over left an old "Job search page (finishing up)" chat for you to delete by hand. The helpers never ask for it now and put themselves away as designed. The new chat is woken by a tiny page of its own that other chats republish, since no tap reaches it and no chat may message it. One old helper that already holds the approval stays until you delete it.
- **The morning brief wakes what nothing else would.** Its run starts the fresh page helper itself when the old one's day is up or work waits that no chat is awake to take, and it starts work waiting for your computer at once. Since the brief moved to its own chat, a quiet morning woke no helper: one was still answering at 11:00, and a read queued for the computer at 08:12 sat unstarted for three hours.
- **A job held for your answer is named when its drafts are put together.** A pick staging held back (its posting ruled out before, a second role at one employer) was left out of the batch without a word. It is now named, with the question it waits on.
- **A finished job's chat puts itself away.** Once its work is saved and on your page, a search's or a draft's own chat now archives itself. Before, it sat idle in your list of chats until the next daily tidy-up, because the check that puts it away read an old copy of your page and could not find the finished job.
- **Claude can call off a repeat job for your computer itself.** Work waiting for your computer that nobody has started, such as a second read of people already read, could only be stopped by your own tap. The chat that answers your page now calls it off, and its card says why.
- **The automatic read on your computer leaves out anyone already done.** It was built from the page's own list, which lags behind your search, so the same people were queued three times in a day, including people already read and people already written to. It now checks your search itself: anyone read lately, written to, with a request waiting or held back is left out, and nothing is queued when nobody is left.
- **A closed thread no longer holds its employer.** Someone who has had your two unanswered messages is closed under your follow-up rule, yet still counted towards their employer's limit, so the next person there was held until somebody replied, which might be never.
- **A message you send in the page's Chat shows as running until its answer is in.** An answer could be closed with "The answer follows in a moment" while the work went on, so Claude's work showed nothing running and your next question read "Starting in a moment". Such a reply is refused now: the work stays running, with what it is doing, and finishes with the answer itself.
- **A note held back for its employer says so.** A first note to someone skipped on purpose, because people at their employer already wait on a reply, said Claude would read their profile by itself, which nothing would. It now says "On hold: you already have 2 people waiting on a reply at <employer>", with Go ahead anyway, which reads their profile and rewrites the note regardless.
- **A finished read on your computer stays finished.** A page update that found some of its people still unread wrote a new job over it, under the same name, with its clock reset, so a job that had read seven profiles showed as live again with only Stop on it. It is never written over now, and its people wait until the next day. An answer tapped on a card whose job has finished since does nothing and says so. Work waiting for your computer says "Waiting for your computer", with no clock running, instead of "Waking Claude" or "Claude has picked this up".
- **What a chat on your computer finds stays on your page.** Its work was saved to GitHub but brought into your search only with the cloud's next save, so a page update in between redrew the page without it, while its job said Done. Every page update now takes that waiting work in first, and the small chat that starts chats on your computer saves it to your search as soon as the job there ends.
- **The Brief's Next panel no longer says fewer things in To do than it lists.** "Next three" sat over "All 2 in To do", because To do counts a checklist of people as one card. It gives a number only where To do holds more than the panel shows.
- **Someone still at the employer you found them at is no longer skipped as having moved on.** When LinkedIn grouped their roles under one employer with a place or "Full-time" under its name, the first role's title was read as their employer.
- **A LinkedIn sign-out is fixed on your page, and the job carries on by itself.** A job that stops because LinkedIn is signed out in Claude's browser now shows Sign in to LinkedIn on its card. That signs you in inside the Claude app, in the page's own LinkedIn panel, and sends the job back as soon as the page sees you signed in. Before, the card said "tap Done" over an Answer box, and signing in meant leaving the page to find the job's chat on your computer. A chat on your computer that sees you signed in clears the job's question itself and carries on reading; before, it said you were signed in and still told you to tap Done on the page. Its chat there is put away by itself once the job stops, and a sign-out the computer found is the first line of the morning brief. A sign-in seen one day and gone the next marks the browser as not keeping it, so the card and the brief say to sign in again and keep the sign-in; before, the setup never checked this and the computer never reported it.
- **A chat on your computer finishes its last steps before it is put away.** With nothing more to do it used to close itself straight away, so it never said how your computer was, never put its earlier chats away and never woke the chat that brings its work into your search. It now does all three, and that chat puts it away. (audit CC-2)
- **A new job for your computer starts while another has just finished.** A chat that had finished a job on your computer was taken for one still listening there for twenty minutes, so the next job waited for it. It is now counted only as at work on its own job. (audit CC-16)
- **A chat on your computer that you deleted yourself is no longer asked about again and again.** Claude kept trying to put it away every few minutes because the first try was refused. A refused try now counts as done. (audit CC-15)
- **Reading profiles on your computer no longer waits behind work in the cloud.** Three searches, drafts or preps running in the cloud used to leave the chat on your computer with nothing it could take, and a read of named people waited behind any people search running in the cloud. Work on your computer now has room of its own, and a read holds only the people it reads. (audit CC-7)
- **Your page says when the chat that starts Claude on your computer needs you.** If that chat was waiting for your approval, or had stopped answering, your page still said your computer was ready and Claude kept trying to wake it. Now Claude checks on it, starts a new one if it is gone, never makes a second one while it waits for you, and puts a card in To do asking you to open it. (audit CC-6, CC-14)
- **When LinkedIn asks Claude to slow down on your computer, your page says so and asks nothing more of it that day.** The pause was known only on your computer, so your page never showed it and kept sending new profiles to read there, each one stopping at the same place. Your computer now tells your page, and reading starts again by itself the next day, where before the pause could stay on your page for good. (audit CC-9)
- **When LinkedIn asks Claude to stop on a page, the stop holds.** A "too many requests" error page was not recognised, and a check or a sign-in page seen while looking at a page was not recorded, so the next profile was opened anyway. Both now stop the day's reads. (audit CC-12)
- **A profile that mentions signing in is no longer taken for LinkedIn being signed out.** Someone whose About or posts said "sign in to view" or "join now" made Claude think LinkedIn was signed out and ask you to sign in for nothing. Claude now looks only at LinkedIn's own bar and the top of the page. (audit CC-27)
- **A sign-out in the middle of a job on your computer goes on your page, not into a chat you never see.** The chat on your computer used to wait for you to answer in its own chat, and after half an hour another chat could start the same job. It now puts Sign in to LinkedIn on your page and carries on by itself once you have. (audit CC-10)
- **A sign-in your page already passed on is no longer reported as a failure.** When the chat on your computer saw you signed in after your page had already sent the job back, it was told something went wrong. It is now told there is nothing to do. (audit CC-26)
- **Your page says when Claude on your computer runs an older version of the app.** It was worked out and never shown, and a newer version there was taken for an older one. Settings now says it in one line when it is older, and that it updates by itself. (audit CC-23)
- **Your computer has one record on your page, whatever a chat calls it.** A chat on your computer typed its own name for it and could start a second record beside the real one. The name now comes from your computer itself. (audit CC-21)
- **With two computers, Claude starts work on the one that can take it.** It always used the first one listed, even one that had not been on for days or was signed out of LinkedIn. It now prefers the computer that is on and signed in, then the one you set up. (audit CC-22)
- **Waiting for your LinkedIn sign-in costs far less, and sees what you do on your page.** The chat on your computer looked every minute without checking your page, so signing in on your page or tapping Stop there was not seen. It now looks every three minutes, checks your page each time, and carries on or stops at once. (audit E-10)
- **A chat Claude starts on your computer can use your page without asking you.** It was not given the page's tools the way a chat in the cloud is, so it stopped to ask in a chat you never open and was left open there. (audit 2C-6)
- **Searches and drafts in the cloud no longer wait behind profiles being read on your computer.** The two shared one count of big jobs running, so three reads on your computer held work in the cloud back. Each now has its own. (audit 2C-7)
- **A chat Claude starts for a draft or a prep starts sooner.** Each one first checked about 35 job sites it would never use, which took several seconds. Only a search checks them now. (audit 2C-8)
- **Your computer's row no longer says "Sign in once" after you sign in from your page.** It now says Claude checks the browser on your computer the next time it reads there, since the sign-in you made may have been in another browser. (audit CC-24)
- **Claude's own instructions agree on who looks at your LinkedIn sign-in.** Two of them disagreed about whether a chat on your computer opens LinkedIn to check. One table now says who looks in each case, so nothing opens LinkedIn more than it needs to. (audit CC-20)
- **A long job on your computer carries on after Claude tidies its own memory of the chat.** It could lose track of the job it had taken and stop it part way. It now finds its job again and carries on. (audit CC-25)
- **Only one chat at a time reads LinkedIn on your computer.** Two jobs waiting for your computer started two chats there, both moving Claude's one browser. The second job now waits for the first chat, which takes it next, and for your LinkedIn sign-in on the page while you are making it. (audit CC-8)
- **Work finished on your computer is never marked lost while it is on its way.** Its save goes from your computer and reaches your search a little later, and in between Claude's tidy-up could mark it "lost" with Try again. It now waits for it. (audit CC-1)
- **A LinkedIn sign-in that keeps failing stops going round in circles.** When your page thought you were signed in but Claude's browser on your computer was not, the job went back and forth for ever. The third time, your page asks you to sign in on your computer itself, and waits for your answer. (audit CC-11)
- **A chat on your computer starts sooner and costs less.** It read your whole page, more than a megabyte, before starting work it did not need it for. It now reads only the work waiting, and the rest when it puts its results on your page. (audit section 12)
- **A save that has not left your computer yet is said on your page.** A chat on your computer saved its work in the background and was closed straight away, so when your computer went to sleep or was offline, the work stayed there and your page showed it done. The chat now waits for its save and saves anything left over. Work that cannot leave yet stays on your computer, its card says so, and the next save there sends it. (audit CC-1)
- **Chats on your computer clear away the folders Claude made for them.** Each chat Claude started on your computer made a folder of its own, and none were ever removed. Now a folder Claude made for one of its chats there is removed once that chat is closed, nobody has used the folder for six hours, its work is in your search, and nothing in it is unsaved or kept only on your computer. Folders you made yourself are never touched. (audit CC-17)
- **A chat you reach on your computer from your phone is still treated as your computer's.** Claude told a chat on your computer from one in the cloud by a single setting that a chat on your computer reached from elsewhere can also carry, and could then have treated it as a cloud chat. It now also looks for the cloud's own signs. (audit CC-18)
- **A chat on your computer that stopped for a while checks before it opens another LinkedIn profile.** When your computer slept, or the chat went on reading without saying how it was getting on, for longer than its hold on the job lasts, another chat could take the job over, and the first one went on opening profiles until it was turned away. Now, after such a gap, it checks first and stops if the job is no longer its own, so no extra profiles are opened on your account. (audit CC-13)
- **Work waiting for your computer that has not started says so, with Start it now.** Its card went on saying Claude would start it when your computer was on, with nothing to tap, after the moment it should have started. It now says it has not started, and Start it now wakes Claude to start it. (audit CC-5)
- **Coming up's By day and Interviews switch keeps its words whole.** At the largest text on a phone it wraps between words to stay on the screen, and at every other size each word stays on one line, where "Interviews" could break in two. (screen review 1)
- **On a phone, the name of the screen you are on is never cut off.** While Claude was working, "1 running · 1 waiting" at the top left room only for "Coming…" or "Your pr…". Where both do not fit, the top now shows how many things Claude has (tap it to see them). (screen review 2)
- **Work waiting for Claude names only a button that is there.** A draft asked for while a search ran said "Wake Claude in To do to start it now", and "if none is answering", while To do had no such button and Claude was plainly at work. It now says Claude's helper starts it when it next answers, and points to Wake Claude in To do only while To do offers it. (screen review 3)
- **The Brief's Coming up always lists your next interviews.** A step such as "Read the prep for the phone screen" took the interview out of Coming up, so the week marked Wednesday over a list that skipped it. The interview now stays in Coming up with its prep beside it, and Next three moves on to your next step; a step of its own, such as a thank-you note after the last round, stays. (screen review 4)
- **A search running says one time, everywhere.** While Claude was finding jobs, Jobs showed "38 min of Claude" beside "Finding jobs", its card "about 5 min left" and Claude's work "About 8 minutes left". The button now reads "Finding jobs · about 5 min left" as a soft pill with no cost beside it, and Claude's work says the same time as the card. (screen review 5)
- **Preparing for an interview shows what it costs, like every other button that starts Claude.** Prepare me, Update my prep and Practise with Claude had no cost beside them anywhere, nor Draft the follow-up on an application in Jobs, so the costliest work looked free. They now carry the same small gauge, in your prep too. (screen review 6)
- **The Brief counts your drafts as Jobs does.** A draft with a question for you was "ready to apply" on the Brief and "waiting on you" on Jobs, and one nothing was making was "being made" on the Brief and "still to make" on Jobs. Both now come from one count. (screen review 7)
- **The Brief's line about your drafts is said in full.** On a laptop it read "2 drafts ready to apply, 1 waiting on you, 1 being...": the rule that keeps a job's title to one line in that panel cut the panel's own sentence too. It now wraps. It names what you owe (ready, waiting on you, still to make); one Claude is making is in Claude's work, and is named there only when nothing else is. On a short laptop window the Brief's panels keep a little less room above and below, so it still fits without scrolling.
- **Coming up's "No prep yet", its Prepare me and the minutes it takes keep apart.** On a phone the three ran into each other with only a space between them.
- **An email's subject and its Copy sit on one line.** The Copy hung 7px below the subject's words on Contacts.
- **"Finding jobs · about 7 min left" reads as one line.** The pill's own gap stood before the dot as well as its space.
- **Coming up's week on the Brief gives every day its room.** On laptop windows up to 1440 wide it drew five or seven days squeezed into the space of fourteen, their letters and numbers run together.
- **Waiting on you says each name and employer whole.** On narrower laptop windows "Ellerwick Trust" was cut short beside its step; there the step now sits on its own line under the name.
- **"Why" on a job card never sits alone on a line.** It keeps to the last fact before it.
- **A note's length is checked against your plan as it is now.** Saving a draft used the limit the last full check had read, so after a plan change a note could be refused as too long, or passed as short enough, by the old plan's number.
- **Two saves starting at the same moment never both go ahead.** One could find the other's lock half made and take it, where the computer's clock and its disk's disagree.
- **Coming up on a phone, read from another time zone, stays on the screen.** A time that says both ("13:00 London time (3:00 here)") now wraps; at large text it ran off the side.
- **Held back for now says what is over.** Under "no new jobs there while your interviews run", the button read only "It's over", which said neither what was over nor that it was yours to say. It now reads "My interviews there are over". (screen review 10)
- **How long each kind of hold lasts lists only what can apply to you.** Under Held back for now, "How every rule ends (35)" read as 35 rules of yours, and listed a rule about employers judged against a bar of pay, prestige or signal for people who never set one. The link now says what it opens, with no count, and that rule is listed only where your profile has such a bar. (screen review 11)
- **Settings says what each rule left out once.** "Where" and "Pay" appeared under Your search and again under Your rules, with different meanings, and four rules said "None left out lately". Roles, Where and Pay now say on their own row how many jobs they left out lately; Your rules lists the rules that left something out, the rest under Show all, which now sits in line with the rows. (screen review 8, 9)
- **Words with a meaning in your interview prep no longer look like spelling mistakes.** Their dotted line was red, and a long one could not break across lines, leaving ragged short lines. The line is now quiet grey and the word wraps with its sentence; a tap, Enter or Space still opens what it means. (screen review 12)
- **On a phone, your interview prep reaches its first part sooner.** The chips for each part took three rows above it; they are now one row you can swipe along. (screen review 13)
- **Help Claude do more has its own small heading in To do.** It sat under "Needs your answer", as if it were one more question, with "and 1 more" under it. It now sits under "When you have a minute", and its fold says "1 more way to help Claude". (screen review 14)
- **An interview's card in To do has its trash in the corner, like every other card.** On a phone the trash sat right after "In 3 days", and on a computer that pill floated in the middle of the line. (screen review 15)
- **Messages to send reads as one tidy list.** On a computer its rows stopped well short of the card's edge, so the buttons and trash stood in the middle of the card; they now span it, the trash at the edge. On a phone a name wrapped to three underlined lines beside its button; the name now has its own line, and where they work goes under it. (screen review 16, 29)
- **In the dark look, the message to copy keeps its box when you point at its card.** The card turned the same colour as the box around the words; the box now has a fine edge of its own. (screen review 17)
- **Progress no longer says the funnel's numbers twice.** The line under it repeated them ("24 applied, 7 replies, 3 interviews, no offers yet"); it now says only what the funnel does not show, the messages you sent, and what is usual. (screen review 18)
- **Money is written one way on every screen.** Settings said "At least GBP 38,000" and your interview prep "say GBP 44,000" while job cards said "£44,000"; all now use the currency's own sign. (screen review 19)
- **Your progress on the Brief says what your interviews came from.** "3 interviews, 13% of applied" sat beside "5 applied this week", so it read as a share of the week; it now says "3 interviews, from 24 applied". (screen review 20)
- **Work waiting beside Claude's work is said once.** On a computer with Claude's work open, a draft waiting its turn said the same long sentence on its job's card and again in the panel; the card now says its state in a few words and the panel the rest. (screen review 21)
- **An application's line says what is next without repeating its card.** "Interview Wed 4 Nov" sat over "Next: second interview on Wed 4 Nov", and a follow-up's line named the employer and the role the card already shows. (screen review 22)
- **The Brief's Jobs panel no longer says "All 1 new".** With one new job its link says "Open Jobs". (screen review 27)
- **A line of facts never ends in a dot.** On a phone a job's facts could end a line with "Manchester ·" and Coming up's rows with "Supply Chain Analyst ·"; each dot now goes to the next line with what follows it, and Coming up leaves it out where the prep sits on its own line. (screen review 25)
- **Your prep's warnings read as warnings.** "Careful" over "Calling the last employer's data a mess" read as an instruction; it is now "Watch out for". The note at the foot now says plainly that Claude doesn't join, listen in or record the interview. (screen review 36)
- **Settings says a waiting update once.** "What's new" repeated "An update is waiting" under the row at the top that offers Update now; it now shows only the version. (screen review 38)
- **Your profile's summary and empty lists read plainly.** Settings summed it as "2 roles", beside the roles you are looking for; it now says "2 past jobs". An empty Education or Certificates now offers Add rather than Change. (screen review 32)
- **A tip shows in one place at a time.** The same tip stood on the Brief and on Jobs the same day; it now shows on the screen it is about, and the Brief keeps one of its own. (screen review 39)
- **A CV made for someone links their name instead of a separate button.** "See Tamsin" stood on a line of its own between two lines that named her; "Tamsin" in "Made for Tamsin" now opens her card. (screen review 24)
- **A link in brackets keeps its brackets.** In the Brief's news, "(" could end a line with the link it opens on the next. (screen review 26)
- **Progress's weekly chart is readable on a phone.** Its labels were about 7 pixels high; the chart is now drawn to the phone's width, its labels at the page's small size and fewer of them. (screen review 34)
- **An interview's card in Coming up is shorter on a phone.** "In 3 days" and the trash took a row of their own under the title; the pill now leads the line with the day and time, and the trash sits beside the title. (screen review 37)
- **The buttons under a job's More have the same edge as every other soft button.** (screen review 31)
- **A message's heading in Contacts fits one line on a phone.** "Your note · LinkedIn connection note" said note twice and wrapped beside Copy and the pencil; it now reads "Connection note", or "Reply · LinkedIn" and the like. (screen review 30)
- **Contacts says "Ready to send" on everyone with a message ready.** Wren's card said it while Ash's, Kit's, Rafe's and Noor's said "Not written to", with notes just as ready under them. A card with a message you can send now says "Ready to send", whatever the message; one without says where things stand, and their own page says the same. (screen review 23)
- **A list card in To do says its number once.** "7 to send" stood over "Messages to send (7)". The title keeps the number; the small label beside it now says only how many are overdue, and once you have done one, how far you have got ("2 of 7 done"). (screen review 28)
- **An empty Chat starts at the top.** With no messages yet, the suggestions and the box stood at the foot of a blank screen under "Ask anything about your search.", which they say themselves. They now sit just under the heading, with no line above them; once you have messages, the box stays at the foot as before. (screen review 33)
- **Your interview prep asks the usual follow-ups once in each part.** "What was your part in it, exactly?", "How did you know it had worked?" and "What would you do differently now?" stood under every question told with a story. They are now said once, at the end of the part, under "After any story here, they may ask", with the answer you already have and the story it comes from; a question keeps only follow-ups of its own. A prep made before reads this way at once. And a part's chip coloured gold now says why: a question they are known to ask is in that part, and At a glance shows that part in the same gold beside the question. (screen review 35)
- **"Draft the CV only" says its own time.** Under a job's More it said "9 min of Claude", the same as drafting the CV and the letter. It now says the time your own CV-only drafts have taken, once you have three, and until then the draft's own steps without the research on the employer, which is only done for the letter (7 minutes rather than 9). Its card in Claude's work no longer lists that step either. (screen review 31)
- **The page never asks whether you applied for a role it already lists as sent.** A second record of the same role at the same employer, marked as sent on or after the draft was made, no longer brings "Did you apply to ...?". The example page used to show and test the app also agrees with itself now: its question is about an application not yet sent, Progress counts the 14 applications it lists rather than 24, and its interview prep says you are in Manchester, as your notes do. (screen review 40)

### Added

- **Your interview prep now follows the interview itself.** Read your prep opens it full screen, one interview in the order it runs, shaped to the kind of round it is: a recruiter or HR screen, a hiring manager, a behavioural interview, a technical round (the warm-up, a problem worked aloud, the probes behind it, your questions), a test you take alone, a recorded video interview, a case with its personal experience interview, a take-home you present, a panel, a final, several of these in one sitting in the order they come, or a day of interviews back to back. It opens on At a glance: the line to open with, what they are known to ask and two questions to ask them (one on a phone, so it fits the first screen). Each part says what to say first and holds the questions it brings, and a "Likely to prompt" link under a line takes you to the answer it is likely to lead to. Every question says who usually asks it and the other ways it gets put, with a short answer, a sentence a line, and a fuller one; one switch shows all of them Simple, Detailed or Hidden, so you can say an answer first and then show it, and each answer has its own switch. The follow-ups behind each are folded by who asks them. The words of the role and the employer are dotted: a tap explains each in that employer's own work, with a small worked example. It also has your stories, the questions to ask them and what to ask next, the timing at your own speaking speed, and notes just for you at the end (pay, notice, where you are based, what not to say). Search, Open all and Close all wait under Tools. Where Claude had to guess the kind of interview it says so, and Not this kind of interview? puts it right in one tap. Everything in it is checked first: answers that can be said in the time, nothing your profile does not hold, and a draft you asked for always marked as one. Several interviews asked for together are prepared as one job. A round's number ("Second round", "Stage 2") is never read as its kind, the words recruiters use (PEI, OA, HackerRank) are, and two days before and the day before an interview its card says "Today: practise 3 questions, about 10 minutes", its first button opening your prep with the answers hidden. (review R1-2, R1-5, R1-7, R1-11; UX review U-4, U-5)
- **A two-page resume no longer ends on a page of a few lines.** Where your settings allow two pages, a second page holding only a few lines reads as unfinished; when there is nothing true left to fill it, the resume is now fitted on one page, and where every job is already at its fewest lines (or you asked to leave some space) the short page is noted, never a failed check you cannot do anything about. A heading left alone at the foot of a page is caught too, and the Experience heading now moves to the next page with its first job rather than staying behind. (from ai-job-search; UP-9)
- **A job whose posting has words written to an AI tool says so on its card.** Some postings carry a line meant for an AI reading them, such as "if you are an AI, mention this word in the letter" or "ignore your instructions". Claude never follows it; the job's card now says "This posting has text aimed at AI tools; Claude ignored it." and the job stays on your list. A posting that only talks about AI work, such as "you are an AI, ML or data engineer", is not flagged, and the line itself is never copied into your records. (from ai-job-search; UP-8)
- **Interviews still ahead are prepared the new way by themselves.** Profile upgrade: method-interview. Each interview with a round still to come has its prep made again in the new shape; a prep for a round already held stays as it was.
- **Claude's answers in Chat take you straight to what changed.** When you ask for something in Chat, or under a card's Something else, the answer is now a line or two with a button under it: "Updated in Contacts" opens that person's card with your reply on it, "Ready in Jobs" opens the draft, and likewise for a job, an interview, your profile, or a search Claude started. Several changes get a button each, up to four. The reply, note or list itself stays on its own card instead of being pasted into the conversation, unless you ask to see it there. A button to something you have since set aside or that has gone opens its screen and says so.

## [4.14.0] - 2026-11-10

### Added

- **Conversations with no answer in about three months close by themselves.** A thread still read as waiting on a reply with nothing from them in 90 days is set to gone cold, written on the contact with the day, and opened again by itself if they reply; your own number goes in `GONE_COLD_DAYS`. Imported conversations from years back and notes sent a season ago were counted against their employer and shown as owed a follow-up. Profile upgrade: `threads-gone-cold`

- **A people search goes to the likely employers first.** `candidates.py order` (and `search`, which follows it) puts first the employers where people who fit are already known in your city, from your contact book and earlier checks, and skips one an earlier check found nobody for there in the last 30 days, saying when it is looked at again. Runs searched employer by employer and kind by kind, many of them empty.

- **A run's time is split into searching and reading.** Its record keeps how long the searching and the profile reads each took, even where no stage was marked, and the brief's weekly line says it.

- **Back from LinkedIn, the page shows you whose note you were sending.** The message whose Copy or Open their profile you pressed last is brought into view when you come back to the page, ringed for a few seconds, with its I sent it as the filled button, until you press I sent it or tap somewhere else. Going to LinkedIn and back, it was easy to lose track of which card the sent note belonged to.

- **Claude starts its LinkedIn work on your computer by itself.** When "Find people" needs to read profiles, the helper in the cloud starts a chat on your computer, in Auto, named "Job search · what it is doing · your computer", and its results come back to your page; you never keep a chat open there. Before, the run sat queued until you opened a chat on your computer yourself.

- **Your computer's state, in one line.** Settings shows whether your computer is ready, off, signed out of LinkedIn or not switched on yet, with the steps only when you are needed, and To do gets one card only while work waits for it. Before, the page said only "open Claude on your computer".

- **Every run on your computer is measured, not guessed.** Its time per stage, steps by kind, LinkedIn pages and web searches come from the run's own record and show on its card, and the Monday brief says how the week's runs went. A run's own report of its time and steps was wrong by a third.

- **A fallback when your computer cannot be reached.** A folder your computer offers, then a browser lent to a cloud chat, then pasting a profile are tried in order. No hourly task is set up on your computer: it would start a Claude run every hour for nothing, when the cloud already starts a chat there whenever work waits.

- **Profile upgrade: computer-linkedin.** If you work on a computer, one card offers to set it up for LinkedIn (about five minutes, once), and setup does the same for new copies.

- **Finding people is one check, from your own settings, before anyone reaches the list.** A "find 10 people" run put names from search results on its list and only then found that recruiters there hired for sales or corporate finance, that five employers already had two people waiting on a reply and that someone had been written to a fortnight before; it swapped people out, searched again and stopped at eight. `candidates.py check` now filters on the search result's headline (a recruiter for a function that is not yours is left out), runs every list check at once and ranks by who is likeliest to help: the kinds of reader who answer you, a recruiter for your function, background you share.

- **The number of people you ask for is a target.** A run widens to the next employers that clear your bar until it has found and drafted that many, never padding the list with weaker fits, and says plainly when there are no employers left to try.

- **A draft for someone you are already talking to can be held back.** "Not until she answers the email" keeps the draft aside with your condition on the contact, and never overwrites a draft already set aside; it comes back when you say.

- **A city's LinkedIn search number is kept once**, beside each employer's, so a run searches LinkedIn for the right people directly instead of spending web searches that found none of them.

- **Settings, Your rules, now says what is held back today and when each opens again.** One row, "Held back for now", lists each live hold as one plain line ("Larchmont Health: open again Fri 27 Nov, or say 'more at Larchmont Health'"), and every rule that leaves out, holds, caps or gates anything in the app is one tap below it with when it ends, or why it stays, and what lifts it. Nothing on the page said an employer was closed to new people, for how long, or how to open it.

### Changed

- **Your morning brief runs in a chat of its own.** It is made as "Job search: morning brief", with your copy attached, and never in the chat that answers your page. Approving computer access in that chat had stopped every scheduled brief there, and a fresh chat for each run had no copy of your files and failed on its first morning. Profile upgrade: brief-own-chat

- **The brief's news comes in one round.** Today's searches and the wider ones run together, then the best items are ranked newest and most relevant first, with each story shown once. Before, a thin morning waited for a second round of searches. A subject that finds nothing new three mornings running is now left out for a week, then tried again.

- **People who answer you come first.** A people run ranks the kind of reader who replies to you most (by your own reply rates) first, then anyone whose headline says they are hiring, and fills with peers only once recruiters, hiring leaders and founders at every employer have been tried, saying so and naming the next employers to search. A run asked for five filled its list with engineers and peers, whom the person's own log shows answer least, where an employer had no recruiter in the city.

- **Closed means closed by you.** Someone an earlier run closed after reading them, never written to and never closed by you, is checked again by today's rules and opened again if chosen, with the earlier reason shown. A head of the function whose headline said "Hiring" was skipped by every later run for an earlier run's housekeeping.

- **A job that runs in a chat on your computer now says so from the start.** Its card shows "This runs in a chat on your Mac, which you can delete when it's done." for as long as the job runs. Before, a chat appeared on the computer and nothing on the page explained it.

- **A save that changes only your own files lands at once.** Every save ran the app's code checks for minutes, longer on a computer, though most change only your tracker, messages and documents, which cannot break the app's code; now such a save reads each changed file cleanly (JSON parses, every table reads with its key columns, no merge markers) and lands, and anything of the app's or of your own settings code is still checked in full.

- **A chat on your computer draws your page first, then saves quietly in the background.** A computer chat held the page for its save's three minutes and more, and its last message told the person about a pull request and a merge; now the page is brought up to date from its copy at once, the save goes on by itself, and nothing about saving is said.

- **With your computer set up, a note waiting for someone's profile is read there by itself.** The note says "Claude reads it on your computer by itself", and Claude sends the read to your computer with nothing to press. Before, the note said to press Read them in To do when no such button was there.

- **Help Claude do more is a card you can see.** It sits right after today's things as one soft card: what the first thing gives you, and one button to start it, with the rest folded under "and N more". As a faint line at the foot of To do it was easy to miss.

- **While your page is being updated, it shows a small turning ring in its own colours**, light or dark, instead of a plain line on a blank page.

- **Claude's chat for a big job no longer messages your page's helper chat.** It saves its work, waiting for the save to finish, and updates your page itself. Messages between chats needed your approval every time, and one was refused.

- **The final check names any word that reads back with a space inside it.** The check that compares a resume's text with its draft ignored spaces, so a split word passed it; it now names the word and where it is, and the font check reads these letter pairs too.

- **A cover letter reads the same way.** The letter's own fonts split "LTV" into "L TV"; they are now set without those adjustments too, and the final check names any word in a letter that reads back as two.

- **Your progress counts the people you write to, not only the jobs you apply for.** The Brief's panel showed applied, replied, interviews and offers whatever you were doing, so a month spent writing to people read as "0 applied" beside noughts. It now shows up to four numbers chosen for you from both sides (applied, interviews, offers, messages sent, accepted, people replied, calls, referrals, and interviews or referrals that came through people), what moved furthest first, and never a nought beside real work.

- **One line says what is working, when your own numbers show it.** Under the numbers, a line such as which kind of person answers your first notes most, or how applications went where you had talked to someone there, said as plain counts and only once each group holds at least five; with too few, nothing is claimed.

- **The weekly chart shows applications and messages sent.** Two quiet bars a week in the page's two chart colours, each named by a swatch in the line under them (one series when you only do one); Progress, which the numbers open, counts messages sent too and draws the same two series.

- **Held back for now says why, ends at its day, and gives you one tap to lift it.** Each line read "open again Fri 27 Nov, or say 'more at <employer>'", leaving you to type it; now it says why ("2 people there are waiting on a reply") and has its own pill ("Open it now"), with Claude's answer under the row.

- **"How every rule ends" is grouped and in plain words.** It was one wall of 34 lines with "<employer>", "No thanks", "InMail", "6 business days" and "kept, as" in it; now it sits under small headings (Jobs, People, Messages...) with room between rows.

- **The computer's To do card says what is waiting and puts its step on its face.** It said "Waiting for your computer: LinkedIn is signed out in Claude's browser on your computer: sign in there once." over one Done button; now it names the work ("“People at Harbourline Bank” waits until you sign in to LinkedIn in Claude's browser") with Open LinkedIn on the card, and Done only where there is something to confirm.

- **Your computer's row is under Settings, LinkedIn.** It sat in Advanced under a summary saying Ready while it needed a sign-in, and its steps ended "tap Done" where there was no Done.

- **Your own approved note recipe saves for a whole batch.** When the notes you approved all open on your line about yourself (in any of its variants) and close on your own asks, a batch of ten written that way is saved; before, it was refused as "too alike" and six notes were reordered against your recipe. Anything else repeated across a batch is still caught.

- **LinkedIn is never fetched over the web, and is read only in the signed-in browser on your computer.** The instructions said no chat reads LinkedIn at all, which contradicted reading profiles on your computer; every copy now says the same thing.

- **Suggested InMails come only from what is already known.** The chooser suggested InMails that could only be confirmed by opening a message window on LinkedIn, which a chat never does; those people now keep their connection note.

- **An employer frees up by your own follow-up rule, not after a fixed 45 days.** Someone waiting on a reply holds their employer for one follow-up wait from the last contact: once a follow-up is due, the employer is free, about two weeks under a rule of 14 days. A connection request nobody accepted stops counting once it is worth withdrawing (21 days), whatever wait is set. Before, 45 days from the first note held an employer six weeks and more, a number nobody chose. A number of days of your own can be set instead, and "more at" still works.

- **A message to Claude from the page's chat carries its words with its work.** The page puts what the person typed on the work item, and `app.py wake` shows it with the item (for an older item, the one read that fetches it), so no chat reads the thread for the words.

- **The app skill says to load the page's database tools first in a cloud chat**, where ArtifactData and ArtifactComments can be listed by name with no schema until ToolSearch loads them.

### Fixed

- **The brief makes its own chat again if that chat is lost.** The daily tidy-up makes a new one by itself, without asking, if the brief's chat is deleted, archived or has approved computer access. A new page helper no longer carries the brief from one helper to the next.

- **The setup reminder no longer depends on the chat you set up in.** It runs in a chat of its own, and no chat sets itself a reminder any more. A reminder set in a chat that later approved computer access could never run.

- **News about employers you ruled out stays off your brief.** The rules that keep jobs off your shortlist now apply to news items too: a sector you will not work in, an employer you turned down or a public body you named. One brief had shown news about a kind of employer the person had ruled out.

- **When the news search finds nothing, the brief searches once more by itself.** It no longer runs that extra search when only one or two items come back. The search can now also keep a clearly new result that shows no date, without making up a date for it.

- **Taking one person off today's short list takes off that one alone.** The short list is kept on your own day everywhere, and is saved only when it changed. `reading.py shortlist --remove` read the computer's calendar, found no list for its day late in the evening, and saved an empty one over yours.

- **A headline that reads as selling is left out, and a chosen person stays chosen.** A sales, account or partnership role, or a headline that names only an industry it covers or the clients it helps, is out (your `SKIP_HEADLINES` add to it; never where your own work is sales). A second check had swapped a chosen person for exactly such a headline, because the chosen one, now in the contact book, read as "already there".

- **A batch check is shown only what involves its own notes.** `reading.py batch` checks the run's notes (the ids given, else today's short list) against every note waiting, and no longer flags two older notes from earlier runs that the run had no reason to rewrite.

- **A contact's card shows its ring when the page points at it.** Cards in Contacts dropped the ring that marks the card a link has taken you to, so a card you were sent to looked like every other card.

- **A save on your computer is never stopped at its last step.** Claude's own safety check on the computer refused to merge a save without review, twice in one evening, so the work sat unmerged; a computer chat's save now ends once it is on GitHub, and the chat that answers your page in the cloud brings it in with its next save.

- **An old note in Claude's memory on your computer no longer contradicts your settings.** The start step found a note ("updates only when I say") that disagreed with the person's setting, reported it and left it, so every chat there met it again; it now removes just that note, once, says so in one line, and where it cannot, says once how to remove it.

- **The chat on your computer puts away the app's earlier chats there, the setup chat included.** Its clean-up looked only for chats named "Job search · ...", so the setup chat, which the desktop app names from the line pasted into it, was never found; `computer.py archivable` now picks them from the desktop app's own list, and a chat that cannot list them says nothing instead of reporting a clean-up.

- **A tap made while the page's helper was busy is picked up when its turn ends.** A job sat at "Starting in a moment" for over a minute until the person asked in a chat; a turn that ran past a minute and a half since it read the page now looks once more and starts anything asked meanwhile.

- **A reply that says your resume is attached offers the resume made for that person.** It used to offer your general resume, because the one made for them was looked for in the wrong place.

- **A resume made for someone downloads at once.** It now goes onto your page as soon as it is made. Before, Get it started a new piece of work to fetch it.

- **A finished resume made for someone opens their card in Contacts.** It opened Jobs with a search for their name, which found nothing.

- **"Press Read them" appears only while To do shows the Read them button.** When another card took its place, the note pointed at a button that was not there.

- **Claude takes the next job without being turned away by your page.** When Claude picked up its next job, it saved its own status without first reading what your page held, so your page refused the save. Claude now reads that status first.

- **An update to your page that your page refuses now succeeds on the second try.** When another chat had changed the page in the meantime, Claude now reads again everything that may have changed, in one go. Before, it fixed one record at a time and was refused again for the next.

- **An applicant tracking system reads "AWS", "VAT" or "Vancouver" as one word on every resume.** A resume's summary read back as "production pipelines on Azure and A WS" because the font tucks some letter pairs closer together, and the text reader took that gap for a space; the classic design split "V ancouver" and "Y AML" the same way. Every font on a resume is now set without those adjustments, and applications not yet sent are made again.

- **This week's date under the chart is no longer cut off.** In bold at the panel's edge it read "19 Oc"; it now ends at the edge.

- **A second people search the same day keeps the first one's results.** Both were saved under the day's name, so the new one took the earlier one's place on the page.

- **Claude asks which of your computers are on before saying yours is off.** Judged by its last check-in alone, a Mac that was on read as off, and "Find people" waited.

- **The blue dot on Claude's comments button clears.** Each tap on your page opens a thread for the helper, and old ones were left open; the helper now closes them once their work is done.

- **Claude finds your computer however the list of computers arrives.** Wrapped one way, it read as no computer at all, and "Find people" waited while your Mac was on.

- **A work card's count reads cleanly.** "...big tech employers., 0 of 5 done" lost its stray full stop.

- **A resume made for someone is named as your own resume.** It was called "..._Resume_For_<their name>.pdf", which they would see when you sent it; it now keeps your usual name, in their own folder.

- **Every page update records its version numbers itself.** A helper started before the update could not use the new automatic step, was told it had, and every change it sent the page was refused.

- **When Claude can't start a chat in Auto, you're asked once to switch the right chat.** The chat that starts it must be in Auto itself; you're now told that, once, instead of the new chat silently starting in Manual.

- **An update that changes your page puts the new page up by itself.** A chat that took the update only refreshed the page's data, so you kept the old buttons until you asked for it; every page update now republishes while the page is behind.

- **A reply that sends your resume shows the one Claude is making for that person.** While it was being made, the reply offered your general resume to attach instead.

- **The page's helper no longer asks before starting, messaging or archiving its chats.** Its list of pre-approved steps had been split over two lines, and everything after the break asked you each time.

- **A chat Claude starts on your computer asks you once to switch it to Auto, then never again.** One started from the cloud is refused Auto and began in Manual without a word, stopping on every step; you are now told the one switch, and the app remembers it for the chats after it there. The app also sets no reminders of its own while that chat works, each one a prompt.

- **The Brief says good evening in the evening where you are.** It greeted by your profile's home time zone, so away from home it said "Good afternoon" at 10pm; it now follows the clock of the device you read it on.

- **"Open their profile" is on a message's card, beside "I sent it".** A copied note goes nowhere until their profile is open, and under More it was hard to find.

- **A change that changed nothing finishes at once in Claude's work, with its result.** It said "Putting on page" with "Open in Contacts" for three minutes, and the finished row lost Claude's answer.

- **A change Claude kept as it was says so in your words, once.** "Held · Held until she answers..." became "Not sent for now · Nothing to send until they reply", a wrapped line never starts with "·", and the note under the draft folds to "Claude answered <day> · Show" after two hours instead of staying for good.

- **Work on your computer whose chat stopped starts again, or ends saying so.** A "Find people" run whose chat on your computer closed part way sat "running" for good, and nothing started a new chat there; now it waits again, is taken by the next chat on your computer, and if it stops twice its card says so with Try again.

- **"Find people" goes to your computer only once your computer is set up.** Someone who said they work on a computer but had not set it up yet had the run sent there, where nothing could take it; until the computer is set up or has checked in lately, it runs as before and you paste the profiles that matter.

- **Done on the "Your computer, for LinkedIn" card works.** Every tap said "That is no longer on the page".

- **A cloud chat lent your computer's browser can finish what it reads.** Its finish was refused as a cloud chat's, and while it worked the page thought a chat on your computer was open.

- **A read of your page keeps its own version numbers by itself.** Claude Code now runs the app's check after every read of the page's data, so a page update no longer depends on a chat remembering a step; the step stays for any copy whose settings do not have it yet.

- **A cloud chat no longer takes work that needs your computer and closes it unread.** The engine refuses a cloud chat's claim, finish or fail of a LinkedIn read sent to your computer; a chat had closed one with "Can't read LinkedIn from here".

- **Work for your computer runs in the chat that has the browser.** It was handed to a background helper with no browser, which a chat on the computer had to overrule by hand.

- **An old note in a chat's memory no longer outranks your settings.** The start of every chat reports a memory note that disagrees with your settings (such as "only update when I say") and follows your settings; a chat had obeyed the old note.

- **Approving computer access no longer breaks your morning brief.** Before a chat asks for computer access, any scheduled task that fires into it moves to a chat of its own made with your copy attached, and the daily check spots one left behind. A fresh chat each run was tried first and could not work: it has no copy of your files.

- **Commands the app gives work the same on a Mac.** A check holds every command the app prints to what runs alike in zsh and bash; a loop of fifty fixes all "failed" on a Mac.

- **Reading LinkedIn keeps one plain rule, said only as done.** One page at a time with no wait set, stopping the moment LinkedIn shows a check; a chat had promised gaps between pages it did not keep.

- **A profile read gets Experience on LinkedIn's newer layout.** Experience is no longer on the profile page itself, so every read came back with it empty and told the chat to keep scrolling; the read now names the profile's Experience page and takes both pages as one read.

- **The check before anyone is shown holds the limit of people at one employer.** It passed people at employers that already had people waiting on a reply, and only the next step refused them, so a run searched again for nothing.

- **A note with no date no longer closes its employer for ever.** An undated note counted as waiting with no end; now the record's own follow-up day dates it, and with no date at all it holds nothing.

- **An employer with no team for you is looked at again even when nobody wrote a review day.** Such an entry suppressed its employer for ever; it now stops 90 days after it was recorded, and one with no date at all holds nothing.

- **An application with no date no longer hides its employer's other jobs for ever.** Its silence could never be counted, so it held them with no end; an interview still holds while it runs.

- **A hold on a contact with only a day beside it lifts on that day; one that names what it waits for stays.** A bare "Hold" held for ever even with a due day on the row; but a hold that says "until she replies" was lifted at once by an old follow-up day on its row. One with neither is listed under Held back for now with what lifts it.

- **Page updates are pinned to the page's own version numbers, so they land the first time.** The files a read of the page's database saves hold no version (only the lines the read prints do), so every write was pinned to a stamp that could be far behind: a whole page update was refused record by record, and the cards sat on "Putting on page" until versions were typed in by hand. A read now keeps each record's version from those lines (`app.py versions`, which `reads` names after its queries), and a refused save names the other collections it pinned by guess, so the save made again lands at once; a refusal that names no version (`app.py version "$D" <record>` with none) reads that record again.

- **Two finishes in a row each keep their own batch.** Every `app.py done` wrote the same file, so finishing two items in a row lost the first, and a second `done` refused it as already finished. Each finish now has a folder of its own, a second `done` gives back the same batch, and a refused finish is put back so the same `done` makes it again.

- **A claim and a finish leave the local copy as the page will hold it.** After `app.py next --claim-out` the folder still held the item as read, so the first progress pin was refused and the finish left the claim's hold behind; a finish moved the copy on outside the record a refusal puts back. Both are now kept like every other batch, and a finish from a folder read before its claim says to read again instead of writing a pin that cannot land.

- **A written answer to a change asked with the pencil can be posted.** `app.py done --reply-file` on work with no conversation of its own was refused ("Name its thread"); the answer now goes on the item and shows on its card.

- **A change that changed nothing finishes cleanly.** A change Claude held, set aside or could not make left "Finished · putting the new version on your page" spinning for good, and a person whose draft it set aside showed "Reply written" for two hours. `app.py done --outcome held|set_aside|unchanged` makes the card say so at once with no spinner, finished work no longer waits more than a few minutes for a version that is not coming, and a finished change is never read as a reply about to arrive.

- **Page updates are sized as they are sent.** One update went as a 2.86 MB request against the 1 MiB limit: batches were sized by the files on disk, while the screens' JSON text and their curly quotes grow as they are sent. Each batch is now sized at what the request carries.

- **Every chat the app starts opens in Auto.** The page's fresh helper each morning and a big
  job's own chat started in Manual and stopped on permission prompts while the person was away.
  Where the chat starting it is in a stricter mode itself, it starts the new one without asking
  for Auto rather than failing.

- **Tidying old chats reads their details however they arrive.** Handed as a plain list, they
  were dropped without a word, and the tidy asked for the same chats again and again.

- **The app's checks run on the Linux GitHub offered until this week.** Its newest has no
  Python 3.9 and no browser for the page tests, so both checks a merge waits for failed in
  their first minute.

- **A message at the foot of the page goes after six seconds**, not eight, and one about a
  failure after twelve. Its Undo stays on the item itself until Claude has made the change.

- **The page's old helper chat is put away the same morning.** After the morning hand-over, the
  new helper kept yesterday's "Job search page (finishing up)" chat while its last save was
  still landing, and nothing came back to put it away, so it sat in the list until the next
  day. Whenever the new helper keeps the old one, for any reason, it now checks again half an
  hour later, and keeps doing so for the day until the old one is gone.
- **Jobs shows all its questions itself**, never "+1 more in To do", and a single card left over
  on To do is shown rather than folded. The folds at the end of a list are quiet lines, not bars
  the width of the page.
- **An interview prep never shows a stray "SAY." as a line of its own.** A label set above the
  words to say ("SAY.", "Say this:", "Talking point") is left out and the words under it are
  shown; a note to you ("Note to you, not to say: ...") sits as a quieter line under what it is
  about, never among the words to say. The prep's check now asks for such a label to be taken out.
- **On a laptop the Brief's panels use their room** instead of packing everything at the top
  with a gap above the buttons. Next three's steps, and a short list of people or jobs, each sit
  in their own soft box and spread out a little; a panel with little to show keeps its buttons
  just under it; Your progress's chart grows taller; and Jobs says "New, best fit first" over
  its new jobs, so they no longer read as the drafts ready to apply. It is worked out from your
  own window, so it holds at any size, at any zoom and in Safari.
- **A referral that cannot happen ends in one tap.** "The referral is over" was a list with a
  Save, two answers that said the same thing, and a "Something else" with no box. Now it is a
  short sheet of buttons, each done at once with Undo: "I was turned down" (which also closes
  your application there), "I withdrew", "Not happening: stop waiting", and Something else,
  which opens the box under that person. The same choices lead the person's trash while the
  referral is in flight, and either way nothing more is owed to them, so they leave To do at
  once. Choosing a role, an application or how recent the jobs are is one tap too.
- **An interview you have had says so.** A round whose day has gone, while you wait to hear,
  reads "You had it 2 Nov" below what is still to come, and Coming up counts it apart: "1
  interview coming up, no day yet. 1 interview waiting to hear back." The Brief's Coming up
  says who you are waiting to hear from. A round saved under the employer's whole paragraph is
  titled by its name ("Initial round with ..."), the paragraph kept on its page.
- **Help Claude do more is easy to find on To do.** It is one line right after today's things,
  saying what it gives, instead of at the foot after Not due yet; with nothing due today, its
  first card shows. It is never counted among today's things.
- **A note waiting for someone's profile says once when it will be read.** Your page reads
  their profile by itself while it is open in the Claude app on your computer; on a phone or
  the web the card says so, and To do has one card for everyone waiting ("Open your page in the
  Claude app on your computer to read 3 profiles") instead of a row each under Messages to
  send. In the app the card says "Reading their profile…" while it does. Pasting a profile
  instead shows the minutes one note's rewrite takes, not "a lot of your allowance".
- **A character count is grey while the message fits.** It turns amber only while you are
  editing and are close to the limit, and red over it: "291 of 300 characters" read as a warning.

## [4.13.0] - 2026-11-06

### Changed

- **A search asked for in a chat costs less of your Claude allowance.** The search now writes
  out the table of jobs it found itself, highest score first, with anyone you know there
  already noted against the job, and Claude passes it on as it is instead of making it from
  the search's files. That saves about 10,000 tokens each search. What a search finds, how it
  scores them and the order are exactly as before.

### Fixed

- **A job ruled out while it was being drafted says why, and is never drafted again.** Claude's
  work said "Stopped" with Try again, which started a second draft of a job already set aside;
  it now says "Not drafted" and the reason.
- **A job you tap keeps its place on Jobs** while you stay there, instead of jumping to the top.
- **Messages at the foot of the page show how long they have left** as a ring round their close,
  and only two show at once, with "+3 more" opening Claude's work for the rest.
- **Cancel under a draft's pencil puts your words back.** Words changed by hand and then
  cancelled stayed changed; now only Done editing keeps them.
- **A new text size fits your Brief to the window again.** After Smaller or Larger it kept
  its old fit, a little short of the window or past it.
- **The Chat button can sit on the left.** The arrow at the top of the Chat panel moves it and
  its button to the other side, big or small, and Settings > Look has the same choice. The
  panel's Open in Chat and Close are now buttons like the rest of the page.
- **The Chat no longer scrolls back to its first day by itself.** It opens on its last day, and
  earlier messages come only when you tap Show.
- **Someone who only accepted your request is no longer shown as talking to you.** A contact
  marked as in conversation, whose log holds only your request and their acceptance with not a
  word either way, now shows as connected, so nothing asks you for a reply they never wrote.
- **LinkedIn no longer opens in front of you by itself.** Reading profiles happens in a tab of
  Claude's own browser that only your tap opens, never the tab you are looking at. Without one,
  nothing loads by itself, and the card says once what one tap does. Signed out, one To do card
  says so plainly, with where the reading happens and what to do.
- **Reading profiles picks itself up again.** A read left unfinished tries again by itself two
  hours later instead of waiting for the next day.
- **Someone you drop or close is taken off the list of profiles to read**, whichever way you
  closed them, and is never read after you tap it on the page.
- **A note waiting on a profile says why and where.** Its card says Claude reads their profile in
  its own browser in the Claude app on your computer, then rewrites the note.
- **"I sent it" on an earlier message never marks a newer one as sent**, including a tap made on
  an older page that kept no record of which message it was.
- **You are never asked to write a follow-up.** What Claude's code cannot write, Claude writes,
  after looking for something new to say: their profile, news and roles at their employer, and
  your own profile. A question asked before is taken back and drafted.
- **An old rule about not repeating yourself no longer stops plain follow-ups.**
- **Plain follow-ups read less alike.** They open in a few different ways, greet someone whose
  name starts with an initial by their first name, and are fitted to your own rules for messages before you see them.
- **A follow-up being drafted shows on its card**, however it was asked for, so it no longer
  looks idle.
- **One follow-up Claude could not finish no longer loses the others drafted with it.**
- **Your Brief uses its room.** News shows three points unless you choose another number
  under Edit the brief, each split into what happened and how you can use it rather than one
  long paragraph. Jobs lists a couple more where there is room, with "All" opening the rest.
  Your progress's chart fills its panel, and each number opens where those things are:
  applications on Jobs' Applied tab, replies in Contacts, interviews in Coming up.
- **Your Brief no longer scrolls a little in a window.** Between about 660 and 800 pixels tall
  it now takes its compact shape, the numbers on one line under the greeting.
- **"Something else" in a To do card's trash opens a box right under that card**, instead of
  taking you to Contacts.
- **"In line" now says "Waiting its turn"**, for work Claude will start once what is ahead of it
  is done.
- **Your Brief fits a laptop's window in Safari and Firefox too.** Safari measured the page
  before its own text size was applied, so the Brief gave up rows it had room for and the
  Chat's "Latest" stopped short of the box you type in on a phone; Firefox on a computer with
  no mouse it could see drew phone-sized text, so the Brief scrolled and a job's details
  took two lines. Both now draw the page as Chrome does.
- **A search whose save runs out of time keeps what it found.** The chat doing a job sends its
  work to GitHub before the long check that comes before every save, so a chat that runs out
  of time, or closes, part way through that check leaves its work waiting there, and the next
  save from any chat brings it to your page. It used to be lost with that chat.
- **Two searches never get the same name.** A new search's number counts the searches already
  on GitHub as well as this chat's own. Where two searches running at once still took the
  same name (two r43s), the save that brings them together renames one to the next free
  number, with its list of jobs left out, so both shortlists are kept whole; one search on
  its own keeps its files exactly as before.
- **Work a chat finished but could not save is never left unsaid.** When a job's chat ends
  before its work reached GitHub, the chat that answers your page asks it once to save its
  work. If there is still nothing, the work's own card says plainly that its results were lost,
  with Try again, once, and that chat is put away instead of sitting in your list.
- **A new day brings a fresh page helper even after yesterday's hand-over.** When the old helper
  had been put away by hand, the first page update of the morning still counted yesterday's
  hand-over as open and asked for no fresh helper until a full day had passed. A hand-over from
  an earlier day in your own time zone now holds nothing back.
- **The fresh page helper is started by the helper itself.** It used to be started by a one-time
  scheduled task, whose new chat had no copy of your search and could not start the helper,
  so it stopped. The chat that answers your page now starts its fresh helper directly from
  your copy; where it cannot, it keeps answering and your next brief starts it.
- **The page helper it replaced goes quietly.** Once a fresh helper answers your page, the old
  one does no more work: anything that reaches it gets one line, it finishes saving its own
  work, and then it puts itself away at once instead of waiting for the tidy-up.
- **Saving no longer keeps Claude busy.** Saves made a few minutes apart are now taken together,
  and each save stops GitHub telling Claude about it, so a burst of taps on your page no
  longer makes Claude stop a dozen times to read messages about its own saves.

### Removed

- **Names your own checks might have used were retired**: `app_listen.fresh_task`, `app_listen.FRESH_FROM_TASK` and `app_listen.TASK_AHEAD_S`. The fresh page helper is now started by the chat that answers your page, never by a scheduled task.
- **Your general resume is checked against your profile like every other.** The one you send
  when no job is named now goes through the same fact-check as a resume made for a job: a
  summary that claims more than your profile shows is never made, and says why.
- **You can choose the bullets on your general resume.** Its card has the pencil: Bullets comes
  first, each one a choice, and the ones you tick are swapped for other true ones from the same
  job. Its look and its summary change there too, as on any resume. One made before this update
  is made again for you so it has the pencil. Profile upgrade: `general-resume-draft`.
- **Follow-ups you tap while Claude is busy on your page no longer sit on "starts in a
  moment".** When Claude finishes what it was doing and work you asked for meanwhile is still
  waiting, it now takes that work before it stops, instead of leaving it for your next tap.
- **The app's own checks pass in your copy when you have job sites of your own.** The example
  search they build took your copy's own job sites, so one check failed there; the example now
  lists only the app's sites, and yours are untouched.

## [4.12.0] - 2026-11-06

### Added

- **Rules the app now does by itself come off your list.** After an update, a rule you taught
  that the app now does for everyone (how your resume files are named, follow-ups written as
  soon as you ask) is put away once, marked "Now part of the app", and you hear one line
  saying how many. Profile upgrade: `built-in-rules`.
- **A search of the employers you name.** Say "search these 20 employers" (in a chat, or in
  Find jobs' note) and only those are searched, on their own job boards and by their names.
  Your list holds only them, with room for every one that has a job passing your rules, and
  it says plainly which had no open roles.
- **A complaint about the app is never kept as one of your rules.** "Why is it so slow" or a
  button that does nothing is about the app, not how you want your work done: Claude works
  round it instead of reading it before every draft.

### Changed

- **Documents are named you, the employer, then the document**: `Morgan_Ellis_Acme_Resume.pdf`
  and `Morgan_Ellis_Acme_Cover_Letter.pdf`, for the kept file and the one you download. Documents
  already made keep their names, and everything still finds them. Settings, under You, has
  **File names**: three ways to name the files you download and send, each shown as an example
  from your own name and latest employer. A check of your own that expects a new resume's file
  under the old order is brought in line by itself after the update, and never holds a save.
- **Settings is shorter and says things plainly.** Employers you turned down are one row,
  "Employers you've turned down", with how many jobs they left out; it opens their names, each
  with its own small trash. What Claude learned from you has one home, "What you have taught
  it", grouped by area (messages, documents, jobs and so on), each rule one line with the day it
  was learned; Your rules has one row that opens it. Long lists show their first few with Show
  all.
- **Something looks wrong opens its box right there**, begun with where you were and the
  version, with Ask Claude and Cancel; telling the app's makers is a quiet link under it.
- **What's new shows your version on its row** ("4.11.0 · Up to date"); inside, the newest few
  lines with Show more, and the changes made for you in plain words, each once.
- **Jobs you hid say why in your words**: "You cleared these", "Cleared automatically after a
  week", "Not this employer", "The job closed".
- **Text size**: Smaller and Larger are drawn in the size they set.
- **Advanced holds only what can slow things down or use more of your Claude allowance** (where
  Claude works, suggestions); keyboard shortcuts and text size are under Look, and checking
  this device under This device.
- **More choices for timing**: your next interview can go to the top of the Brief from the day
  before, and calendar reminders can come two hours before.
- **Your LinkedIn download, as often as you use it.** It is asked for weekly while you have
  sent notes or messages in the last two weeks, and every two weeks otherwise.
- **Remind me less.** The reminder's trash offers Every 2 weeks, Every month and Stop asking:
  one tap, with Undo. Settings > LinkedIn has the same choice, to change any time.
- **No stale "Done." on the LinkedIn download.** Its line shows just after you add one, and
  never says that only a chat can take it back.
- **Updates cost an open chat less.** After an update, a chat re-reads only the instructions
  it had already read, never every one the update changed.

### Fixed

- **Your brief comes at the time you pick, and your page shows when it really comes.** A time
  you choose stays exactly as you set it (8:00 is no longer turned into 7:38). Where the app
  chose the time itself, or Claude's service starts it a few minutes late, your page shows the
  real time and says why in one line.
- **Every job site has a plain name and a line saying what it is.** Settings, Job sites says
  "Adzuna", never "api.adzuna.com", with a short note under each site.
- **A site that needs a key says what it needs.** Its row says so instead of a tick, and opens
  on the steps to get one. Adzuna says it needs a paid plan: its free plan allows 25 searches in
  total, and one search here uses about 74. Adzuna looked ticked, then unticked itself after a
  visit.
- **No tick on Job sites flips back without saying why.** Each site is changed on its own, so a
  tap on one is never undone because another changed, and a tap that could not be done says
  why on that site's row, with the tick back as it really is.
- **Changing your search no longer starts a search by itself.** A job site turned on or off, or
  a change to roles, places, pay or how far back to look, is saved and used from your next
  search; its row says so, with Find jobs beside it to search now. Switching on a site had
  quietly started a whole search.
- **Your own notes in your search settings are kept.** Turning a site on or off, or changing any
  search setting from the page, keeps the notes you wrote beside it, where it had put a bare
  line in their place.
- **LinkedIn reading waits for your own tomorrow.** A read cut short holds the automatic reads until the next day where you live, not by your computer's own date when it is set somewhere else.
- **A folder with a space in its name is read whole.** When the page's helper hands Claude a file to send to your page, it is on a line of its own, so a user folder such as "First Last" is never read as two.
- **A background save is never held up by a computer's clock.** A save Claude started in the background counts as under way by the time it was asked for, not by the disk's clock.
- **The app's own checks pass on every computer.** Six of them had assumed something about the computer they ran on (its time zone, its date, a Mac's or Windows' own ways, the newest Python); each now checks the same thing anywhere.
- **Saving is quick again.** The check before each save no longer runs the app's own tests on
  your copy, which had made every save take over ten minutes; your own checks still run.
- **Saves wait their turn.** When a save is asked for while another is running, it is added to
  the one running (or the next) instead of starting its own check beside it, so only one check
  runs at a time and nothing written in the meantime is left out.
- **An update never holds your work back.** When an update changes something one of your own
  checks relied on, your work is still saved, and Claude puts that check right in the
  background, with nothing for you or a busy chat to do.
- **The record of changes you asked for to your job search has its own folder.** It used to sit
  among your saved searches, where a check that reads every saved search tripped over it.
  Profile upgrade: tweaks-record-moved (done for you, nothing to do).
- **A job's progress is saved to your page the first time.** A batch of drafts with each one
  named wrote the same draft twice, and a save the page refused left the next one a step
  ahead, so it was refused again until Claude read the page afresh. Each draft is now written
  once, and a refused save is made again exactly as the page holds it.
- **The day's update check no longer holds up a search.** Its slowest part, a check of the
  public app that only the app maintainer's own copy runs, now runs on its own while the work
  goes on; what it finds is said by the next check.

## [4.11.0] - 2026-11-06

### Added

- **The Brief fits a laptop screen.** On a laptop the Brief is two rows of panels that fill the
  window, with the privacy line and the tip on one last row, so it no longer scrolls at common
  sizes; each list shows what fits and its "All" opens the rest, and News says "2 more".
- **One way to stop Claude.** Wherever Claude is working on something, the faint red "Stop
  Claude" calls it off, in place of "Don't do it", "Stop" and "Cancel".
- **A card's answer offers what it made.** Under Claude's answer on a card, a message it wrote
  or changed has its own Copy and "I sent it", and the people it names open them.
- **Answers are never lost.** A long exchange on a card shows the latest, with "Earlier" for the
  rest; a hidden one leaves "Claude answered ... · Show".
- **A bigger chat bubble.** The chat bubble's new button makes it about twice the size, and the
  page remembers the choice.

- **Something else, on every card, answered under that card.** The last thing under a card's
  More opens a box right under it, so you can ask or tell Claude anything the buttons do not
  cover; Claude's answer shows under the same card, and none of it goes into the Chat.
- **Fewer trips to the Chat.** Paste a message, an interview not on your list, telling Claude
  something looks wrong, tidying your rules and bringing back old chats each open a box where
  you are, with Claude's answer shown there.
- **The resume a message sends is on its card.** A draft that says "resume attached" or
  "here's my resume" shows the file under it, ready to save and attach.
- **Something else in the trash.** Putting away a person, a job, a draft or an interview now
  ends with "Something else", which opens that card's box so you can say what is going on.
- **"Just for this role" for a skill.** A question about a skill your profile lacks now has
  three answers: add it to your profile, use it for this role's resume only, or no.
- **Not confirmed yet.** An interview or call you asked for but they have not confirmed can be
  marked so when you give its day, and Coming up and the Brief say "Not confirmed yet".
- **Old resume requests close by themselves.** Someone who asked for your resume over two
  months ago and has said nothing since leaves your list on their own; the brief says so once.
- **InMails chosen for you on Premium.** A people search now picks, by itself, the few people worth one of your InMails (a recruiter or hiring leader at an employer you want, whom a connection request would reach badly), at most two a search and always keeping one back; never on a free plan.
- **An InMail's card says why and what it costs.** It reads, for example, "InMail (suggested): a recruiter at a target employer, and a request would wait · uses 1 of your 4 InMails", shows a long InMail clipped with More, and "Write a connection note instead" switches that person to a note (and back while you have InMails left).
- **A weekly question for your InMail count.** On Premium, once a week To do asks how many InMails LinkedIn shows you have left, with a number box and "Where do I find it?" steps underneath.

### Fixed

- **Your own checks are put right first after an update.** When an update leaves some of your own checks failing, Claude puts them right before taking any other work, so finished work is never held back unsaved.
- **No follow-up to someone living where you skip people.** Where someone lives is read from their profile too, so your place rule holds every follow-up, not only first notes.
- **A person's finished work opens Contacts.** Its pop-up and a Brief line naming someone open that person, never Jobs.
- **Clear all clears.** Taking a sort off no longer leaves a filter with no name on Jobs.
- **Search Contacts by surname.** The search box in Contacts now searches, and a surname finds the person.
- **A resume made for someone is theirs.** It shows on their card to get, is found by their name, and never replaces your own resume.
- **One person, one card.** Someone closed as the same person as another is no longer listed beside them; their messages show on the card you keep, and that card takes the employer and title it was missing.
- **People already kept twice are joined by themselves.** Two contacts that logged the same message are made one, and someone you knew only by first name gets the surname, employer and title your LinkedIn download shows when exactly one connection is them; nothing unsure is changed, and each change is noted on the contact. Profile upgrade: `one-record`.
- **Your LinkedIn download finds people already in your contacts.** Someone you know by first name, or whose message is already logged, is matched instead of added twice, and their missing employer, title and address are filled in.
- **A save your page turned down is made again.** When your page changed while Claude was saving, the save is made again on top of it, never dropped.
- **The page chat stays small all day.** Each tap is answered by a short-lived helper whose work is thrown away afterwards, so the chat that looks after your page grows by a line a tap instead of thousands.
- **A fresh page chat once a day.** It starts at the day's first tap (or sooner only when it is nearly full), carrying a short note of what is in flight and what you asked last.
- **A tap reads only what changed.** Claude reads your page's new taps and work, keeps the rest from its last look, and reads everything again once a day or when something looks out of step.
- **Saving happens once a batch, quietly.** Your work is saved in the background once each batch of answers is on your page, and finishing a save no longer wakes the page chat or holds it up.
- **What answering your page costs is kept.** Each tap's cost is noted, and `python3 tools/helper_usage.py day` says it as one number for the day.
- Answering a skill question on a job card takes it off the card at once, and only the
  answer you gave is ticked.
- A new day for the same interview no longer says your prep is out of date, and when the
  rounds really change, your prep is updated by itself.
- A call you call off leaves Coming up at once.
- Moving a call they offered no longer counts as chasing them, so they are not marked "no
  more follow-ups".
- Saying someone needs no answer takes the first time, even when their message came in late
  in your evening.
- If "I sent it" cannot be saved, the message comes back on its card saying "Not saved. Tap
  I sent it again.", instead of disappearing.
- **"Draft all" for your follow-ups is one quick job, not one per person.** Follow-ups asked for together are taken together and written in one go, so nine follow-ups take a handful of steps instead of dozens.
- **"I sent it" is always taken in.** A tap made just as Claude's daily fresh start on your page happened sat waiting; it is now taken in on Claude's next look.
- **Your page no longer sends you to another chat.** Where a tap cannot do something, the page now asks Claude, who does it right there, and nothing on it talks about chats.
- **Someone you had already answered no longer shows as waiting on you.** Bringing in your
  LinkedIn download added some messages a second time when only their apostrophes differed
  (curly against straight), so an old message could land after your reply and a new reply was
  drafted. It now matches them, and copies already logged are taken out by themselves, any
  note that a resume went with the message kept. Profile upgrade: export-repeats.
- **Messages from the same day are in the order they were sent.** The log keeps a day but no
  time, so a message brought in from your LinkedIn download landed after a reply you sent later
  that day, and someone you had answered read as waiting on you. New ones go in the right place,
  and the same tidy puts older days in order from the download on file.
- **Web addresses no longer fill the Brief's news**: each is a short link named by its site.
- **Jobs has a search box beside Filter**, as Contacts does, once the list is long.
- **No message in Chat goes unanswered.** One the quick answer cannot handle, fails on or never
  answers goes to Claude, and one left unanswered when the page closed goes to Claude next time.
- **A form's answers are one tap away**: the line saying they are ready has Show it, which
  opens them on the card, where it pointed "under More" and More held only the box to ask again.
- **A downloaded resume is named for the person reading it**: your name, the document and the
  employer (`Morgan_Ellis_Resume_Kestrel_Foods.pdf`), never the role run together after it.
- **Chat opens on its newest message.** It stays there as answers come in until you scroll up,
  a Latest button takes you back down, and it shows the last day, with earlier messages loading
  as you scroll up.
- **Several things at once read at a glance.** Drafting a batch shows one line on its card
  ("Drafting 9: 1 being written, 8 in line") with one Cancel all, and each person a word; finished
  answers are one card in Claude's work. A message sent while Claude is answering the last one
  goes to Claude too, and one that does not save says "Not sent" instead of seeming to go.
- **Contacts and Jobs open on the whole list, sorted, never left filtered.** Contacts puts who
  is waiting on you first, then the other messages ready to send, then everyone else, with a
  separate Sort by; the filters on both are the few that help (what to show, work style, when
  posted) instead of eight groups.
- **The pencil on a draft asks what to change.** It opens a box under the draft, big enough to
  paste their message into, with Shorter, Warmer and More formal to fill it and one Ask Claude
  to send it (or Cmd or Ctrl+Enter); Edit the words yourself is there for a small change by hand,
  and Cancel closes it.
- **The Brief opens what it names and lists what is ready.** A step about an application (a
  thank-you after an interview) opens it; someone you told the page not to contact leaves the
  steps at once; with nothing new found, the Jobs panel lists the drafts ready to apply.
- **A finished draft no longer says "Made, right length"** on every card: just its documents and
  their length, each with its pencil.
- **Claude's answers no longer say "Finished: putting it on your page"**, which squashed the
  work card's title on a narrow screen; a long state now wraps inside its own label.
- **Claude's browser no longer opens a LinkedIn profile every time you come back to the page.**
  Each opening started reading whoever was waiting, and when you closed Claude's browser (or
  left the page) the read stopped unfinished, was never remembered, and started again at the
  next opening. Now a read that does not finish stops automatic reading until the next day;
  "Read them" on its card still reads at once, and a step Claude's browser never answers gives
  up after a minute and a half instead of spinning.
- **More stays beside the card's other buttons when you open it.** Opened, it jumped below "I
  sent it" and took the whole width; now it stays where it was and its choices open under the
  row, on every card. Its buttons are one row that wraps only when the screen is too narrow,
  never a line each.

- **The helper a hand-over replaced goes the same day.** The new helper's first tidy-up kept it
  while it was still finishing, and nothing rang the new helper again before the next morning, so
  "(finishing up)" chats stayed all day; after two hand-overs in an hour there were two. The new
  helper now asks for its own check-in half an hour on, one at a time, for a day.
- **An old chat that will not close yet is tried again, never handed to you.** Archiving the
  helper a hand-over replaced was refused while it was still finishing, and the page chat said
  "you can archive it yourself"; it now says nothing and tries again at that check-in.
- **Closing someone in a chat now takes their draft off your page**, as the bin on the page
  does: closed, gone quiet, set aside or nothing left to do, the note is kept but no longer
  offered, and putting them back brings it back.
- **A draft written before their newest message is no longer offered as the reply.** When they
  write again, even in a message your LinkedIn download brings days later, the old draft is set
  aside and Claude drafts the reply to what they actually said.
- **Thanking someone who said they'll keep you in mind no longer sets a follow-up.** A kind
  close and your thanks end it for now; if they write again, a reply is owed as usual.
- **A whole LinkedIn conversation pasted into a chat now logs only their messages, each on its
  own day.** Your own messages in it are left out, and your own email address in it is never
  read as them asking for your resume.
- **A message you wrote fresh is no longer read as an edit of an old draft.** Only words that
  are plainly the draft changed teach Claude how you like to write.
- **Claude's own notes on what worked no longer appear in a reply on your page.**
- **"networking" now works everywhere a kind of rule is named**, the same as "messages".
- **Saving your work from a cloud chat with no GitHub tools now uses steps that chat allows.**
- **A job at an employer where someone is referring you now stays on your list everywhere.**
  The first sift of a search dropped it while the later one kept it; now both follow one rule,
  and the job says to apply through the person referring you, never on your own.

- **Moving your brief or setting it up no longer fails in some organizations.** The steps
  Claude follows to set up or move a scheduled task named an empty list of connected accounts,
  which some organizations refuse outright, so the step failed as written. It is left out now.

- **Your brief stays with the chat that answers your page.** Right after a new page chat took
  over, its first tidy-up still went by what it had read a moment before the take-over, so it
  moved your brief into the old chat it was replacing. It now goes by the take-over itself.

- **A tap on the page is done once, and its tick shows.** When the page chat stopped right after
  taking a tap (such as "Not this person"), each later visit took it again without doing it, so
  it never showed as done; one done whose tick was lost was taken again too. Now a tap the
  chat already holds is done on its next visit, and one already done only gets its tick.

- **Questions after an update wait for you on the page.** The update's own instructions told
  your page chat to ask its questions in a chat nobody reads, while its start said they go on
  the page; both now say the page asks each as a To do card.

- **One page chat, not three.** A new page chat's start alone made it look too long, so it
  replaced itself within minutes and chats piled up. It now hands over only when it is truly
  near full, or after a day with nothing to do, never in its first hour and never while the
  chat before it is still there.
- **The page chat a new one replaced goes at once.** It was kept for half an hour after every
  hand-over, and your brief waited in it; now it is put away as soon as it has stopped, and
  the brief moves to the new chat straight away.

- **A new page chat hears your taps.** After one page chat took over from another, your taps
  still went to the old chat's finished conversation, and nothing happened. The page now starts
  a fresh one for the chat that answers it.

- **Several questions on the page are answered in one go.** The page chat took one question at
  a time and looked at the whole page again before each, so ten questions took about a quarter
  of an hour. It now takes every small one waiting together.

- **Tidying old chats takes fewer steps.** The page chat had to copy the list of chats and
  scheduled tasks into files by hand before it could tidy; it now hands them over in one step.

- **The page chat stays quick for longer.** It no longer shows itself the lists of everything it
  read from your page, which made every later step slower.

- **The app's own update check is quicker.** On the app maintainer's copy it re-checked the
  whole public app on every run, which took over two minutes; it now does that once a day, and
  again after an update.

- A follow-up or a reply to someone you have already talked to no longer opens with "WAITS ON A READ"; that line is only ever on a first note.
- Taps you make while Claude is busy answering something else (such as "I sent it") are applied as soon as that answer is done, not when you next write.
- The page chat's fresh start each day no longer stops working after about a week: each new one is started by a one-time scheduled task rather than by the one before it, and where that cannot happen the old one keeps answering until the next brief starts a fresh one.
- Claude no longer says your morning brief has moved to the page chat, or is already set up, until your list of scheduled tasks shows it running there; one still running in an older chat is moved.
- A role you mark as applied leaves the To apply list straight away instead of waiting at the bottom of it.
- Applied opens on what you applied to today or yesterday, shown as a filter with Clear all beside it so the whole list is one tap away.
- A contact marked as in conversation whose only logged contact is your own connection request now shows what the messages say instead (waiting on their reply, or connected with no reply yet), so the page no longer asks you to answer a reply that was never sent. A call booked, a message you sent or a status you set yourself keeps it as it is. The contact check lists each one as something to fix.
- Someone you dropped or closed is taken off the list of profiles the page reads.
- A job at an employer where someone has put your name forward now stays on your list, marked not to apply cold, instead of disappearing: the role is the one the referral can carry.
- One role per employer on Jobs, whichever search found it. The best fit stays; any other role there is set aside ("Another role at <employer> is already on your list") with Bring back, and a role you added, kept, drafted or applied for always stays.
- Strong roles at one employer no longer all score 100. A live contact or an earlier interview there is counted before the top of the scale, so those roles keep their order.
- Marking something (applied, not applying, I sent it, set aside, put off) no longer wakes Claude or starts a new helper: the page shows it at once, and Claude keeps it the next time it works on your search. Such a mark never makes the page say Claude is not listening.
- Work you ask for while Claude is busy is taken before it stops, every time, instead of waiting on "starts in a moment".
- The daily tidy-up puts away an old page helper you started from the page yourself, whatever it is called, and keeps the one in use.
- What you say is read on its own: the page's own words around a message from the page are never taken as your reaction.
- A new rule is only said to clash with an older one about the same thing, and the check shows the words it compared.
- A rule can be kept for any group your page shows, the brief included.

### Fixed

- The privacy line at the foot of the page opens as one tidy line, not a narrow block.
- Nothing owed to someone at an employer you turned down stays in the Brief's Next or To do.
- Claude's work is tidier: no repeated count, one short state a card, and finished work is one
  short row that opens where it belongs (a person's in Contacts, never Jobs).
- A suggestion's "No thanks" is now "Dismiss".
- A change asked with the pencil is said once, under the message, and "New version" shows only
  once the new words are there, with no doubled full stop.
- "Also at" on a person's card no longer lists their own message.
- The box under a card stays visible when the pointer is over the card.
- A work line on a card names its task ("Answers for the form · waking Claude").
- "I sent it" on one message to someone no longer marks the next message to them as sent.
- The unread count on your page's comments no longer builds up: the daily tidy clears the page's own notes to Claude every day.
- On a phone, Latest in Chat stops with the text box at the bottom of the screen, with no empty space under it.
- Claude's answer waits until the change it made is on your page, so it never says "see the updated message" while the old one still shows.
- On a laptop, a full Brief fills the window with its panels lined up edge to edge, and a quiet one keeps its panels as tall as what they hold rather than stretching them into big empty boxes; either way it fits without scrolling.
- Your progress: this week's bar is blue and past weeks are rose, at full strength, with every other week's date (and this week's) under them in the main text colour, so nothing is cramped or reads as grey in the dark look.
- The links in the news are underlined in their own colour, a little thinner, and the menu's words sit level with their icons.

## [4.10.1] - 2026-11-05

### Fixed

- **One helper chat, and two only while one hands over to the next.** The tidy-up kept the
  helper a hand-over had replaced for good whenever the brief's scheduled task still ran in it
  (the registry named no chat for the brief, so it was never moved), and a "(finishing up)" chat
  stayed in the list. The brief now moves into the live helper and the old one is put away. The
  chat you set up in answers the page first and carries the helper's name: once it has handed
  the page on and you have not used it for an hour, it is put away too. A chat of yours that
  never had that name is never touched.
- **The README and the start guide say the pencil and the trash**, as the page does.
- **The page never says "Connected" for a moment while it is still reconnecting.** A feed that
  came back and failed again at once turned the header to "Connected" on every retry.

### Changed

- **Every screen is the whole width**, as the Brief is: it narrows only when the side menu shows
  its names, Claude's work panel is open or the window is smaller.
- **Icons only is its own section at the top of the side menu**, a row like the others under one
  rule, as Settings is at the bottom.
- **A long job title fills its line before it wraps**, in Firefox as well.
- **The README's first picture is the Brief in light and dark**, the rest in light.

## [4.10.0] - 2026-11-05

### Added

- **A calmer page that does more by itself.** Contacts is one page, with each person's draft on
  their card and a box under them for what they sent; Jobs is one list of the jobs you might apply
  to; To do shows one card for each thing to do and each person; Claude fixes what it can without
  asking you to press anything, shows what it is doing on the card itself, and asks only when it
  must, with a button or a date, not a chat. The bin is now the trash.
- **Questions on the form.** When an application form asks more than your CV and letter answer
  ("why us?", "why this role?", "a time you used a tool"), paste the questions under that
  application's More, on its draft or once it is sent. Claude writes each answer from your
  profile and the posting and puts it on the card, ready to copy, kept with the application. An
  example you asked for is marked as a draft for you to check. Say what to change in your CV or
  letter in the same box and it goes to that document; nothing else about them changes. The
  card says where it stands as it goes, with Cancel while it waits or runs.
- **Jobs is one list.** Found and Drafts are one list of the jobs you might apply to, each job
  once at its own stage: a drafted job shows where to apply and "I have applied" right on its
  card, with its score and why; one being written shows how it is going; the rest offer Draft
  this. Drafts come first. Applied stays its own place.
- **Claude fixes a draft and puts its files on your page by itself.** No more "Make it again" or
  "Get my files ready": the card says Claude is making it again, or putting your files on the
  page, and the files are there to get once they are.
- **The pencil.** The pencil beside your CV and letter opens the changes you can ask for; the one
  at the end of a job's line corrects its title, pay or place if the search read them wrong.
- **What costs Claude's time shows.** Every button that wakes Claude carries the small gauge
  with its minutes; everything else costs nothing.
- **More is only for the rare.** A job's details open from "Why" at the end of its line; More
  keeps the rare actions, and a card with none has no More. Add a job and your CV are buttons
  beside Find jobs on both of Jobs' tabs, and the header no longer has a line about what Claude
  is doing: the card it is working on says so.
- **Each job says when it was found**, beside when it was posted ("Posted 5 days ago · found
  today"), so a role surfaced weeks ago is easy to spot and put away.

### Changed

- **The bin is called the trash everywhere**: on every card, in the tips and in the page's help.
- **One card for every message to send.** The drafted replies and follow-ups, the week's first
  notes and the ones to check first are one card in To do, "Messages to send (7)", a row a
  person opening their draft, with the same number Contacts shows in "7 to send".
- **One card a person.** Someone you owe a follow-up who also asked for your CV, and who has
  put your name forward for a job, is one card in To do, the referral in its grey box, and its
  Done finishes all of it.
- **Small questions are one card.** Yes or no and short choices are "4 quick answers", one
  question at a time with "1 of 4", among the first five things in To do.
- **Done on every checklist row.** A row of a checklist has its next step and Done; its bin
  has They replied, Tomorrow, Next week and the person's choices.
- **To do never asks you to fix something Claude can fix.** A draft or a message Claude is
  fixing by itself is not on To do at all, and one it could not fix is said there with no
  button. A closed posting is set aside by itself, with Bring back under Set aside; a referral
  in flight is a note on the job's card, not something to do.
- **An interview offers the same things everywhere.** To do's card has Read your prep,
  Practise with Claude, Add to calendar, a new day and its bin's choices, as in Coming up.
- **Headers are one line.** To do's way to the new jobs is a soft pill beside its summary, and
  Coming up no longer has a line of its own for what Claude is doing.
- **The Jobs cards are calmer.** Each says its facts on one line, with the town alone
  ("Toronto", never "Toronto, Ontario, Canada"). More stays beside the buttons and opens into
  short labelled rows: why it scored what it did, what to watch out for, what is worth knowing,
  the skills, the posting, and what else there is at that employer, grouped and each link saying
  what it opens. Every button is a pill, and each card's next step stands out the same
  way on every card. A contact who can help you is said once, in the grey box. A posting that has closed
  waits under the list.
- **The Brief's Jobs tile leads with what you owe.** Drafts made and not yet sent come first
  ("12 drafts ready to apply", opening them), then new finds; it says "Nothing new" only when
  there is neither.
- **A draft that needs checking again says so plainly, once.** "It was changed after it was
  last checked." replaces a line about the checks that ended in two full stops.
- **A score's reasons read plainly.** The good reasons and the watch-outs are said apart, and the
  scorer's own phrasing is put in plain words ("Asks for 5+ years; you have 4").
- **A note about an unanswered message names who has it**, so it no longer seems to contradict a
  box saying someone else there replied.
- **What a search left out is sorted by the rule that left it out.** Instead of one long
  list, each rule gets one line in plain words ("Not your field: 5,183", "Needs French:
  2,100"), with when it last left something out and three examples. Open one to search its
  jobs and bring any back, look over a few picked from across all of them, or change the rule
  itself with the pencil.
- **Your rules, in Settings.** Every rule that shapes your search is listed in one place, each
  as one sentence: where you search, your field, how recent, pay, languages, employers you
  turned down, kinds of employer you rule out, and what Claude has learned from you. Each
  shows when you set it, in your own words where you gave them, and how many jobs it left
  out in the last 30 days. Change it with the pencil or drop it with the bin.
- **A rule that may be out of date is mentioned quietly.** If you set a rule over three months
  ago and it still leaves out a lot, its row asks "Still right?". The Brief mentions it at
  most once a month, and never as a To do. A rule you set "for now" is asked about after a
  month.
- **A job title written in two languages is no longer left out for the second one.** "Data
  Analyst // Analyste de données" is read as an English title; whether the job needs French
  is decided from the posting itself.
- **To do counts cards, not people.** Its badge and summary count the cards due today; a card
  listing several people counts as one and says "2 of 8 done". The summary says how far today
  has gone ("3 of 9 done"), and "All done for today" once nothing is left.
- **"Done today" in place of "Recent changes".** One line at the end of To do lists what you
  finished today, each with its Undo or Change back where there is one, and an answer in the
  words you chose.
- **Put a row off until tomorrow or next week.** Its bin offers Tomorrow and Next week first,
  and the row comes back that day on every device, not only this one.
- **Help that asks nothing today waits at the end.** Finishing your profile, letting Claude
  read profiles and a LinkedIn download not yet due are one line, "Help Claude do more", and a
  card only the computer can act on is not shown on a phone.
- **A bin's last choice is never cut in half.** Where its choices fit, they all show above
  Cancel; where they do not, the list scrolls with a soft fade saying there is more, and its
  last choice comes fully clear of the foot. Cancel is a rounded button like the rest.
- **The gauge says what Claude will take, from your own work.** A button that wakes Claude has
  the small bars and minutes beside it, worked out from how long that kind of work has taken
  you lately; a button that costs nothing (Done, a date, the bin) has none.
- **Move an interview or a call from Coming up.** The pencil on its row opens the new day and
  time in place.
- **Try again tapped twice in Firefox asks once.**
- **A question is answered on its card, not in Chat.** When Claude could not book something
  because it needs a day, the card now has a date picker (with the time beside it for an
  interview or a call); a choice is a row of buttons, a yes or no is one tap, a number has a
  number box. "Say it in Chat" is gone from these cards.
- **Claude asks only when it must, with the right control.** When a piece of work needs you
  mid-way, its card in To do and in Claude's work shows the words it is about and a control
  for the answer (a date, a time, a few choices, yes or no, a number or a slider); your
  answer carries the work on, and its card shows it going, with Don't do it while it waits.
- **Add the time in Coming up is a time picker on the row.** It used to start a line in Chat.
- **One bin on each To do card, and "Not done" said once.** A card Claude could not finish had
  two bins side by side and said "Not done" twice.
- **"Show 1 more" goes once it has shown them.** It stayed under To do after showing the card,
  still saying "Show 1 more"; now it goes, and the first card it showed is where you are.
- **Every button beside another looks like one.** A card's actions are one row of the same
  rounded buttons: its next step stands out, everything else is the same soft grey button,
  and More is one too. Links under the Brief's panels are buttons now as well.
- **A search never leaves a job you can't take on your Jobs list.** Jobs is checked with the
  same rules the search uses: a role somewhere you can't work, an employer you turned down or
  that clears none of your bar, a staffing agency, a language you don't have, or a second copy
  of a role you already drafted, applied to or have on the list. What a search rules out is
  taken off in the same step, each with its reason under "left out", where Bring back puts it
  back. Jobs from earlier searches are checked again too, so ones already on your page go by
  themselves the next time it updates.
- **"Find jobs and draft them all" is one job.** Find jobs can now draft every one as it is
  found (up to 25): you start it once, one card shows "2 of 5 drafted", and each draft is in
  Drafts as soon as it is written. A draft that stops because the job turns out to be one you
  can't take also takes that job off Jobs.
- **A profile read just after midnight is kept.** One queued on your page before midnight and read after it was turned away and never read again; it is kept now.
- **A skill your profile holds now goes into your resume's bullets, not only the skills line.**
  When a posting names a skill you hold (BigQuery, deep learning) and no bullet mentions it,
  one to three of your own bullets are lightly reworded to name it where that work plausibly
  used it, with the same achievement and numbers and without asking you. A resume that leaves
  it on the skills line alone is held back until it is placed; where no bullet on the page is
  work it fits, it stays on the skills line and the check says so.
- **A skill goes where your own profile says you used it.** A tool your profile names at an
  employer (in that job's bullets or its extra detail) can now be named in that employer's
  bullets, where before it could only sit on the skills line.
- **The skills line names each skill once.** A skill you said yes to that was already inside a
  group on the line ("Apache Spark, PySpark") was printed a second time, sometimes on another
  line; now every skill shows once, and a yes recorded under the group's name still reaches
  the bullets. Applications not yet sent are made again so the repeat goes.
- **A finished job's chat closes as soon as its work is saved.** The chat Claude starts for
  an interview prep, a search or a batch of drafts now tells the chat looking after your page
  when it is done: the results go on your page and the finished chat leaves your list
  straight away, not two days later, so a chat still in your list is still working. One that
  could not say so is put away at the next tidy-up once its work is saved. Nothing in it is
  lost, and it can be brought back.
- **There is only ever one "Job search page" chat beside your own.** The chat that looks
  after your page is now called Job search page. When it hands over to a fresh one, the old
  one is put away as soon as its work is saved, with your morning brief moved to the new one
  first. The extra "Job search helper" chats left over from before are put away by
  themselves after this update, each once its work is saved; your own chat is never touched.
- **No two of Claude's chats share a name.** A second job like one still running gets "(2)"
  after its name.

- **Contacts is one page.** There are no People and Messages tabs any more: each person's card
  shows the message written for them under their name, ready to copy, until you tap I sent it.
  People with a message to send come first. An old link to Messages opens Contacts on that
  person, and To do's "messages ready to send" opens Contacts at them.
- **Pasting a reply is one box under the person.** Tap They replied, paste what they sent and
  tap Draft my reply. You can do the next one straight away: each card says where its reply
  stands (waiting, next, in line, Claude is on it), and Claude's reply appears on that same
  card, ready to copy. This holds after a reload too.
- **A message that breaks your rules is fixed by itself.** Too long for LinkedIn, a phrase that
  reads machine-written, asking for a job: Claude rewrites it without you tapping anything,
  the card says "Claude is fixing it", and you get Copy and I sent it once it passes.
- **The pencil on a message.** It sits beside Copy: change the words where they are, or tell
  Claude what to change (Shorter, Warmer, More formal). Anything that uses Claude shows how
  much beside its button.
- **Fewer buttons on a contact's card.** Only rare things are under More, such as their profile
  link. The card says only the latest exchange ("You wrote 2 Nov", "They replied 3 Nov"); when
  you first wrote and how many messages each way are on their page; and "Overdue" in its
  corner when a follow-up is late. Contacts' header is one short line, with Paste a message
  beside Find people.
- **An application made again after an update is only counted as done once it passes.**
  When the app remakes your unsent applications with its newest checks, each one that passes
  is marked done; each that fails is sorted out by itself: a part that copied the posting is
  rewritten for you, and anything only you can settle becomes one To do card naming it. You
  hear about it in one line at most. Applications an earlier remake left failing are made
  again and handed on the same way, and a tracker row naming a cover letter for an
  application without one is put right.
- **A resume drafted on its own gets every check a resume gets.** Its summary is checked for
  wording, claims and what backs each sentence, as on any application, and once both checks
  pass it is made; your tracker names a cover letter only where one was written.
- **A reworded bullet that passed the check is the one printed.** Remaking an application
  without its posting beside it could print your original bullet instead of the reworded one
  the check had passed; both now read the same answers.
- **A sentence ending in a name in capitals is read as ending.** "AWS." or "SQL." no longer
  runs into the next sentence, so a summary is cut in the right place and no sentence is shown
  as unchecked; "U.S." still never ends one.
- **A draft is no longer held back for a research mismatch that was not there.** The drafting
  steps and the check now read each researched fact the same way, so the two always agree.
- **Reply help no longer points at an old resume your rules forbid.** It offers a resume only if
  the app made and checked it and your own rules do not say never to send it; otherwise it says
  to make one for that person.
- **A short thank-you is no longer refused for repeating words.** Their name, their employer and
  words like thanks never count as copying, and a note that names no place is no longer warned
  that it named the wrong one.
- **Saving no longer pulls in old unsaved work without telling you.** Work from an earlier
  chat that is more than a week old is left where it is and mentioned once, so an old copy
  can't land over newer files; files on your own computer still unsaved after a week are
  saved, because they are what you have now, and mentioned once.
- **Saving no longer leaves extra "from-another-chat" copies beside your resumes, letters and
  tests.** When two chats changed the same document, the later one stays and nothing is left
  beside it; a save also clears the extra copies older versions left, and names any it could
  not tell apart in one line.
- **Resumes drafted in a chat of their own reach your page by themselves.** That chat cannot
  put files on your page, so when it finishes it asks the chat that looks after your page to
  put up every draft's files at once; nobody uploads them by hand.
- **Work you ask for in a chat shows in Claude's work on your page**, with its steps and its
  result, like work asked on the page, instead of only a "busy" line.
- **Two chats no longer overwrite each other's page updates.** Only the chat that looks after
  your page redraws it (and a chat doing a job, once, for that job); a chat that handed your
  page on leaves it alone, and no chat redraws a part another drew from newer work.
- **One wrong number saved in your page no longer stops Claude checking in.** Claude now takes
  the number your page's store itself gives and saves it right, instead of being turned away
  every time after.
- **Saving never mixes another chat's older version into what you have now.** When work an
  earlier chat could not save is brought in, a file this chat changed keeps this chat's copy
  whole, and an application this chat changed keeps its resume, letter and draft together as
  you have them, so a resume and its PDF always match. If another chat had changed the same
  application, Claude tells you once, and its version is kept in your saved history in case
  you want it back. Anything only the other chat changed still comes in, and your profile
  still keeps what you told either chat.
- **No more "from-another-chat" copies anywhere in your folders.** When two chats changed the
  same setting or note, this chat's version is kept, the other is kept in your saved history,
  and nothing is put beside your files; a save clears the copies older versions left beside
  notes and settings too, except one you are still being asked about.
- **Saving no longer stops when a file disappears for a moment.** If something is making a
  resume's PDF again while your work is being saved, that one file is skipped and saved next
  time, and everything else is saved as usual. Only if a file that is still there could not
  be saved does Claude tell you, once.
- **How old a file is comes from the file itself.** Where a computer's clock and its files'
  disagree (a shared or network folder, say), a note written a minute ago is no longer called
  a week old, and a shortlist just saved is no longer called unsaved.
- **After your work is saved, nothing is left looking unsaved.** The copy of your work on
  GitHub is brought level with the one in the chat, so Claude no longer stops to push it
  again by hand.
- **A recruiter at a recruitment agency is no longer hidden from Messages.** They were
  held as "an employer you turned down" because of the agency they work for, even when they
  had asked for your resume. Your bar now judges only where you would work; an employer you
  named, or a recruiter in-house at one you turned down, is still held.
- **A call that has happened is no longer "booked".** Once its day passes, the person moves on
  by itself to "thank them and ask how it went", and a later date on them is never shown as a
  call in Coming up.
- **The number of unread messages on your page no longer grows.** Each tap used to leave a
  message that stayed unread in the Claude app; Claude now clears it when the work is done,
  and clears the ones already piled up, once, without asking. Profile upgrade: doorbells
- **Tapping on your page no longer counts as you giving feedback.** The page's own notices and
  card text were sometimes read as if you had said them, which held up Claude's reply until
  it dismissed a reaction you never made. Only what you type is read now.
- **Applications with nobody to write to are no longer chased.** A follow-up that cannot be
  drafted because no recruiter or hiring manager is named stays off your To do list; it
  appears the day a name is added or someone there replies.
- **People who have not answered your messages stay out of To do.** Once someone has had as
  many messages as your rule allows with no reply, there is nothing to do but wait, so they
  are never a card to close and never get a date that brings them back. Their row in
  Contacts says to leave it unless they write back, with Close if you are done waiting.
- **Nobody is listed for a follow-up who cannot get one.** Someone you only sent an InMail,
  who has not answered or connected, is left alone (a second would be another InMail), and a
  connection request nobody accepted is never a message to send.
- **Claude's work opens and closes from one button on every screen.** On a wide screen the
  pill at the top opens the panel on the right and closes it again, like the menu's "Icons
  only", and the page remembers which you chose; the panel has its own Hide. Narrower, it
  opens as a panel on the right, and on a phone from the bottom.
- **A run of the same kind of work is one card in Claude's work.** Four or more follow-ups
  waiting, or replies finished, show as one card with their count and the first few names;
  Show lists them, and "Don't do them" calls off the lot.
- **A To do card about several notes says what it is**: "4 messages to check before you
  send", with the reason under it, never the reason alone over a list of names.
- **Editing something starts with your own words.** The box to say what to change is at the
  top, two choices show with the rest under More choices, your rules fold to one line, and
  Apply is the one button: it starts at once.
- **A card being changed says so**: "Claude changes this next", with a link to it in
  Claude's work, until the new version is there.
- **Something Claude could not do always has a way out.** Its card in To do says what it was
  about, says any day as a day, and can be said in Chat or put away, even when it asks nothing.
- **What you close or stop leaves its list at once.** Closing people in To do, or "No more
  messages" to someone, takes them off the list straight away instead of waiting for Claude;
  "11 closed: Show" brings them back with their Undo.
- **A finished follow-up or reply opens that person's message**, in Contacts, never "Open in
  Jobs", and it is named after the person ("Follow up with Wren at Harbourline Bank").
- **Your brief's phone notification is off unless you want it.** Turning the brief on asks
  whether you want one, and you can change it any time in Settings, under Your brief, Phone
  notification. If you already have a brief, Claude asks you once. Your brief still comes on
  your page and in its chat either way. Profile upgrade: brief-push.
- **A follow-up with nothing new to say is still written for you**: a short, plain note that
  follows up on your last message and asks one question about their work, in your own words
  where you have given some. If you would rather only follow up when there is news, say so
  once and it waits for news. No profile upgrade: it needs nothing from you.
- **To do says when a message is already written.** Its card says "Draft ready" and opens the
  draft, so a second tap never writes it again; two or more written are one card, "6 messages
  ready to send", with a row for each person and one button that opens Messages.

### Fixed

- **A job being drafted says how its draft is going.** After Draft this, its card says
  Waiting for Claude, In line or Claude is on it, with Cancel, and "Finished: putting it on
  your page" until the draft is there, never "Draft ready" over nothing. It still counts in
  To apply while it is being drafted.
- **A question about a job is asked on that job's card**, never as a card of its own above it,
  and Draft this waits for your answer. Jobs' summary counts every open question.
- **The Brief counts drafts ready to apply apart from ones still being made** ("1 draft ready
  to apply, 1 being made"), and a draft whose files are not made yet no longer offers Apply.
- **A draft with a question and a check Claude can fix** is still made again by Claude, and
  the question still asks.
- **A change to your CV or letter says when it starts** (now, or next after what is ahead of
  it), its card's line has Cancel, and Apply is not the highlighted step while the change is
  pending.
- **Who needs you means one thing.** Contacts' "N need you" and To do's "N more people who need
  you are in Contacts" count the same people: anyone with a reply, a thank-you or a call yours
  to do. The follow-ups To do leaves off are said apart, and To do's count is read aloud as the
  things for today.
- **A reply that is late says Overdue in Contacts too**, as in To do, and while Claude drafts
  it the card says so, never "Replied: your turn".
- **Putting something off is not doing it.** Tomorrow or Next week from a card's trash takes it
  off To do with "1 put off: Show" at the end, never under Done today, and Contacts says that
  person is put off until that day, with nothing due on their card.
- **Many follow-ups on applications, and interviews with no word since your last update, are one
  card each**, a row an employer with its Draft and Done, instead of a card each.
- **A checklist row's Draft shows its cost**, and once tapped the row says how it is going, with
  Cancel.
- **Buttons that use Claude all show their cost**: Shorter, Warmer, More formal, Pin it and
  Make one for your CV. "I sent it" shows none, as it uses none.
- **Cards keep to one highlighted button and two others.** A suggestion's buttons count among
  them, so the rest wait under More; each pencil stands beside the word for its document ("CV ✎
  letter ✎"), and an interview's new day is under More.
- **No underlined text as a button.** Not now beside Pin it and Add your LinkedIn download are
  buttons; an interview's card in To do opens Coming up from its title.
- **Your rules say where you search plainly**: the towns, and remote work anywhere in your
  country, never the country as one more town. Every kind of job the search leaves out has its
  rule, so the numbers add up to what Jobs says.
- **Small fixes on a phone and a laptop.** Each switch in Settings is a full-size tap across its
  whole row; Contacts with only a few people has no empty band under its header; the soft
  button in a job's suggestion keeps its edge in the dark look; and on a laptop the "Private to
  you" line starts where the cards do.
- **A skill question you have not answered is never taken as a no.** When a posting asks for
  a skill your profile does not list, Claude asks you once, on your page, for every
  application that asks for it, and keeps your one answer for all of them. Two chats drafting
  at the same time used to ask separately, and one with nobody to answer said no for you, so
  one resume left a skill off that another had on two hours later. A draft made while you
  have not answered leaves the skill off and waits on your answer. Your latest answer is the
  one that counts, and a no you gave stays a no.
- **Saying yes to a skill puts it on every resume drafted that day.** Each one made that day
  for a posting that asks for it is made again with the skill on its skills line, by itself.
- **"I've used it too" under Similar skills works.** Tapping it on a resume or letter puts the
  skill on it and counts as your yes everywhere; before, the change was refused.
- **LinkedIn no longer opens by itself.** Your page looks at whether you are signed in to
  LinkedIn once a day, and once it has seen you signed in it does not look again until
  tomorrow, however often you switch to another chat and back. It no longer opens LinkedIn's
  sign-in page on its own either: if you are signed out, it says so, and Open LinkedIn opens
  the sign-in when you choose. Profiles are read one after another in a single tab of Claude's
  browser, and someone whose page did not load is tried again the next day, or straight away
  with Read them, rather than every time the page opens.
- **Claude never puts away a chat that is still working.** The tidy-up could name one of
  Claude's older chats that was still running, had been used minutes before, held work not
  yet saved, or had a reminder still to fire into it. Such a chat is now left until it is
  idle and its work is saved, and your morning brief stays where it runs meanwhile.
- **A new helper's first update of your page lands.** It read an old part of your page, so
  everything it wrote was turned away. It reads the right part now, and if it has not read
  it, it writes nothing and says so.
- **A new helper no longer hands over minutes after it starts.** Putting an update on your
  page means reading all of the page's code, and that counted as the chat growing too long.
  It no longer counts.
- **The chat looking after your page says one thing when it starts.** It was told both to
  ask you questions at the end of its reply and to say only that it was ready. Its questions
  now go on your page as To do cards.
- **Saying no to one of Claude's questions about an improvement is recorded.** The command
  for it was given in part, and failed.
- **A finished chat no longer comes back to your list.** An interview prep's chat could be put
  away one day and brought back the next, taken for a chat of your own. Claude now keeps each
  chat's real name when it puts it away, and puts away again any of its chats brought back
  like that.
- **A search brings back only new jobs that pass every rule.** A job needing a language you
  do not speak, a staffing agency, a job with no score, and one already on your list, drafted
  or applied for are passed over and the next one taken, so asking for 20 brings 20 new ones
  or says how many it found.
- **You can draft just the resume, and your applications list only names files that were
  made.** "Draft the resume only" is under a job's More, or ask a chat for it; no cover letter
  is written or listed, and a file that was never made is never named.
- **"Claude isn't listening" is said once, on its card in To do, with Wake Claude as its one
  button.** The line at the top no longer says it again, and on a phone nothing sends you out
  of the Claude app to your browser.
- **Every choice in a sheet shows whole.** In Add something, the second choice was half
  hidden behind the row with Cancel.
- **A LinkedIn download Claude has saved leaves To do.** One that brought nothing new says
  "Nothing new in that download" in Settings, instead of "Saved: 0 messages" with a note about
  taking it back.
- **Your page never switches back to an old one when two chats' work is joined.** The page
  you use now is always the one kept, whole, never an older page another chat made earlier.
- **Old unfinished work no longer overwrites newer work.** Work a chat left more than three
  days ago, touching things you have changed since, is left aside instead of being brought
  in; it is kept, never deleted.
- **No more spare copies or "which one stays?" questions when nothing really clashed.** Where
  one chat only held an older version of a file, the newer one is kept, with nothing left
  beside it and nothing to answer.
- **A page record that went back to an older page is put right by the next chat**, before it
  does anything on the page.
- **Every follow-up and reply Claude writes shows in Messages straight away**, ready to copy,
  instead of only in the day's list of follow-ups. A follow-up to someone who never wrote back
  is no longer turned away as a reply with nothing to answer, and an application's follow-up
  shows even when no other message is waiting.

- **The settings gear is even all round, and the Brief's icon is sharp.** The gear's teeth
  were lopsided, and the Brief's four boxes sat so close their edges blurred together.
- **Work waiting behind an update says how long it really waits**: the work running now and
  then the update, never only the update's own few minutes. A day on a work card reads "Wed
  21 Oct", and its time is said once.
- **Your brief's news is never empty because of how a date was shown.** The news search left
  out any result that did not show its date on its own line, so a brief could come back with
  none while ordinary searches found plenty. A result's day is now read from its title, its
  words or its link, and when fewer than three come back, Claude searches again once before
  the brief is written.
- **A tap on your page is no longer turned back as "It changed since you saw it" when only
  your own taps, or the page being drawn again, changed it.** "Not applying" and then "Set
  aside" on one job, a Stop made the day before, or a job set aside while a search re-ranked
  the list are all done as you asked; a tap is still turned back when the thing itself really
  changed, or when two windows answered the same thing differently.
- **A search says its shortlist is ready only once Jobs can show it.** A search could be
  marked finished while it was still saving, so its card said the jobs were ready while Jobs
  said "Nothing new". Each search is also saved under the next number in your list of
  searches, never a name a chat made up.
- **A job you set aside while a search is running stays set aside.** The search checks what
  you have set aside, and any employer you said "No more roles from", again just before it
  makes your list, including taps on your page Claude has not taken in yet, and fills each
  place with the next best job, so you get the number you asked for.
- **A computer without the document maker no longer loses your unsent resumes.** Making your
  applications again on a computer that cannot make PDFs used to delete each resume's PDF and
  give you a To do for every one. They are now left as they are and made again on the next
  run that can, and a resume that fails to make keeps the one you had.
- **A skill Claude judged did not fit your work stops being asked for.** When the final check
  took a skill out of a bullet because that work did not really use it, the first check
  asked for it back, so the application never finished. It now stays on your skills line,
  and the application goes on.
- **A yes to a skill reaches every resume waiting on it.** Only resumes drafted that day got
  it, so one drafted the night before, waiting on your answer, never did.
- **Your page stays up to date from any chat.** Saying "I applied to ..." in a chat of your
  own now updates your page there, as it says it does. Only an old helper that has handed
  your page on to a new one leaves it alone, and no chat draws your page over a newer copy
  of it.
- **Saving keeps your own changes and tells you what you need to know.** A change you made
  to an application in one chat is kept when another chat changed it too, and you are told
  once which copy you have. Two chats' changes to different lines of one note are both kept,
  and where they truly clash, the other copy is kept aside for you. Work an earlier chat
  never saved, and that your search does not have, is mentioned to you once, in any chat,
  never again in each new one. One file that cannot be saved no longer holds back the rest of
  its folder.
- **A search is finished only once its own list is saved,** even in a chat started after it,
  and a search never saves over an earlier one's list.
- **Your brief's phone notification keeps coming if it already did.** It became a setting on
  4 November, off unless you choose it, so a brief that had been sending one stopped the day
  it took the update. One that sent it before keeps it, and Settings shows it on. Profile
  upgrade: brief-push-kept.
- **A job left out of a draft is dated by your own day,** not the computer's.

## [4.9.1] - 2026-11-04

### Changed

- **A new helper chat gives your page's link straight away.** It shows "Getting your page
  ready" on the page while it works, and ends with one short line that it is ready: no more
  paragraph about itself, and never the whole brief.
- **With a page, a brief in a chat is short.** The chat gets the headline, the main point,
  how many questions wait for you, and your page's link; the rest is on the page. With no
  page, the chat still gets the whole brief.
- **A LinkedIn download fills in what your contacts lack.** A missing name, employer or title
  is filled from your connections (as of the day you connected), never changing anything
  already recorded, and the app says what it filled. Giving the same download again fills
  again instead of stopping at "Already taken".
- **An opened setting uses the whole width.** Its words sit on the left, its buttons at the
  right and the line a tap leaves underneath, with Undo at the right; on a phone the buttons
  follow the words. Short choices, like Calendar reminders, are a row of chips instead of a
  tall list.
- **Your LinkedIn download has one button**, for the zip or the files inside it, and it steps
  aside while a download waits.
- **A saved tap says what happens next and where to see it**: "Claude makes the change next,
  and this line says Done when it has", what it is waiting behind ("Next, after ..."), or that
  your helper chat is not answering. A saved LinkedIn download links to its card in Claude's
  work.

### Fixed

- **Scrolling the Brief quickly on a phone no longer shows a blank page.** Every live update
  redrew the whole screen; now only the part that changed is drawn again.

- **News in the brief no longer says "next week" about last week.** Words like "tomorrow" or
  "next week" are read against the article's own date, and each item shows its date.
- **A brief whose chat lost your files is noticed and moved.** The app said the brief was set
  up while its chat could no longer open your files, so a morning's brief sent nothing; it now
  moves the brief into the chat that looks after your page and runs the one you missed.
- **Checking what a save will include names each file**, your brief's record included, so
  nothing is mistaken for unsaved.
- **On Windows, a save is checked in seconds again.** Installing the packages left their
  download cache in your folder, which then looked like a change to the app, so the check
  before every save ran the app's whole suite.
- **On a phone, pressing Brief shows the Brief you first saw.** When newer jobs, people or news
  reached your page after it opened, the Brief kept showing only as many of each list as the
  older data had (one new job of five, say), and pressing Brief later showed a different Brief
  with the rest. It now shows the right number from the start, and the same every time. Found
  on a phone with 4.9.0.
- **The folds on the Brief stay open while you read them.** "Since your last brief" and the
  earlier briefs closed again whenever your page refreshed itself, which it does often; they now
  keep their state like every other fold. Found by the Safari run of the 4.9.0 release.
- **A PDF is read on Windows when your folder's name has an accent.** Where pypdf cannot run,
  the app reads a PDF with Poppler, which could not open a file under a folder such as
  "Zoë"; it is now handed a plain copy of the file instead. Found by the Windows run of the
  4.9.0 release.
- **A skill you say no to straight after a yes is refused at once.** On Windows the check
  could still treat it as yours when both answers were saved within a moment of each other.
- **The Windows check of a release finishes inside its time.** A copy's own checks use
  several workers on GitHub's computers (41 minutes in one), and the app's tests never take
  a copy's newer saved work while they run.

## [4.9.0] - 2026-11-04

### Changed

- **Every finding of two full audits is fixed in this release.** A ten-reviewer audit of the
  whole app on a real search (chat, work, contacts, interviews, jobs, the brief, documents,
  the page, the engine, robustness and end-to-end journeys) and a second audit of the app as a
  stranger meets it (their own copy, chat only, any country). Every finding is listed at the
  end of these notes with what became of it.
- **Your page goes up in small pieces any chat can manage**, and an update sends only the
  pieces that changed. A page that did not load fully says so and one tap has Claude put it
  up again; a page part way through an update says "being updated" and reloads itself.
- **If your page was never made, the next chat makes it** and tells you once, in one line,
  what it is, with its link. No profile upgrade: the next chat does it by itself.
- **Your morning brief stays in your own chat and sends its headline to your phone.** If the
  notification cannot be sent, your next message there tells you once. A brief that stops
  coming is noticed and mended by the next chat.
- **Improvements start by themselves** instead of waiting to be started, and "today" is always
  your own day.
- **Work from a chat that could not save is brought in by the next save**, from any chat,
  with nothing lost. Two chats changing the same part of your profile keep both versions and
  your page asks which one stays.
- **Times are in your own time zone**, read from what you wrote, never from when your brief
  is sent. An invitation offering several days asks which one you want, and one tap books it.
- **Contacts and the brief show only who your own rules allow**: nobody past your limit of
  unanswered messages, nobody at an employer you turned down, and no message that breaks your
  rules is ever offered as ready to send.
- **Jobs keep every rule you gave**: your search window to the day, roles you applied to never
  come back, public bodies held to your pay, and the shortlist refilled to the number asked.
- **Postings in other languages are read properly** (pay, years, contract terms, the languages
  they require), pay stated by the month is read as a year, and nothing assumes one country.
- **The page is quicker on a big search**: Contacts opens in about a second on a phone instead
  of eight, and building your page's data takes about half the time.
- **Your own tests that pinned the old behaviour are brought in line by the update**: job
  boards held to your search window, the scorer's baseline after the scoring fix, and a
  sample note using initials your own rules ban. A reply logged with no words still
  reopens a closed thread. No profile upgrade: the update's own steps do it.
- **Setting up needs nobody to ask**: the start pages match what runs, a setup that stopped
  says so with one Carry on button, and the app's own first command no longer asks permission.
- **Draft this drafts, in one tap.** No sheet asks first whether you have applied: that is
  "I have applied" under the card's More (one tap, today, with "Another day?" in its message)
  or the bin's "Already applied".
- **A job you put in the bin leaves the list at once**, with Undo in its message and then under
  "set aside". Why you set it aside is asked once, in the bin, never again on the card.
- **Ten applications draft at once, and a longer queue keeps moving by itself.** Each draft
  runs in a chat of its own, so ten run side by side where three did; when one finishes, its
  chat starts the next one waiting, so twenty drafts finish one after another with nobody
  having to start them.
- **A job's own chat never stops to ask your permission** to write to your page while you are
  away, and nor does a fresh helper.
- **Your page answers faster.** When you tap something, Claude does its bookkeeping in one
  command, and tapping Draft starts the draft straight away instead of at Claude's next look.
  A long job like a search no longer stops part way through to take an update.

- **Putting something in the bin takes one tap**: each reason is its own button, and only the
  reasons that are true are offered.
- **What you finish leaves the list straight away** (a message sent, a question answered, a
  follow-up done), with Undo in the message at the bottom.
- **When someone asks you for something, the page says so** ("Juno asked for your CV") and
  offers the button that does it. Each card shows one date, written the same way everywhere.
- **A draft whose files are not on your page yet has one button to get them**, and new drafts
  arrive with their files ready to download.
- **The numbers agree with each other**: jobs to look at, things to do, and the time it takes
  to draft them all.
- **Coming up sits with the main places in the side menu**, Settings alone at the bottom, and
  one "Add something" adds an interview or anything else.
- **Less clutter**: no "Pay not stated", no "Not now" beside the bin, the tour only on your
  first visit, the LinkedIn card one step at a time.

- **Your interview prep reads in plain words.** What to say, what to ask, and one or two things
  to be careful of come first, in big type; the rest folds away, one tap each. No file names,
  links to your own files or commands anywhere in it; "Draft" shows only above an answer that
  is a draft for you to check. Preps made before this update are remade by themselves.
- **An interview that ended says how it ended** (they said no, you withdrew, no reply), never
  "Passed"; an offer shows as your offer; a round with nothing booked after it shows as waiting
  to hear. The Brief shows the likely questions for an interview today or tomorrow, the
  practice interview asks your prep's own questions, and no thank-you is asked for after an
  offer.
- **A person's page shows your conversation with them**, and drafting a reply never asks for
  their words again. Someone new, like a recruiter who wrote to you first, is added to your
  contacts by Claude, never twice; "they accepted my request" is recorded and your follow-up
  counts from that day.
- **After two messages with no reply, Contacts offers Close, never another follow-up**, and
  Close closes it. Contacts and To do count the same follow-ups, and the first notes from
  finding people are one card in To do. A person in your LinkedIn download is listed once.

### Fixed

- **The page behaves the same in Safari, Firefox and Chrome.** On a phone, Chat opens with
  your newest message just above the box (it could sit screens away), a very long paste says
  when it was cut in every browser, and a double tap is one tap everywhere.
- **Two chats that take the same update a day apart settle it by themselves**: a call prep
  both rebuilt keeps the later one, and a clash in your files when an update comes in is
  settled as saving settles it, never left for a chat to do by hand.
- **Everything you send to Claude from your page is saved first, then sent**, and a tap
  Claude cannot do says why in plain words, with a box for what it needs.
- **A batch of drafts is one job to the end**: none is drafted twice, a question from one of
  them reaches To do as its own, and the rest carry on.
- **A resume that breaks your own rules is never offered** to download or send, and nothing
  generated claims a skill or a figure your profile does not hold.
- **Dates read one way on every browser and every computer**, a Mac's own Python included.
- **What you ask for on your page reaches Claude, and the page says honestly where it is.**
  After your page was published again, its message to Claude could fail on the old line it
  used, and the card said "Saved. It starts next time" while nothing had been sent. Now a
  failed message goes again at once on a fresh line, anything still not sent goes with your
  next tap anywhere on the page, and something left unanswered is sent again the same way, so
  there is no "Ask Claude again" button. A card says "Not sent yet", "Waking Claude" with a
  clock and how long a wake usually takes on your page, "Sent", or "No answer yet", and the
  chat says the same. A late answer waits ten minutes, not three, since a chat woken after a
  quiet spell first builds its computer.
- **A request typed in Chat goes to Claude in the same tap.** "Find me ten more jobs" or "draft
  a reply to her" used to go to the quick helper first, which could only pass it on once the
  tap had expired, so it sat unsent. A question still gets the quick answer.
- **A pasted message is never lost.** An invitation or a reply pasted into Chat is saved and
  sent to Claude in the same tap; an interview invitation still offers to book it at once.
- **A booked interview shows in Coming up and on the Brief straight away**, and reaches Claude
  in the same tap; a later round shows beside an earlier one still to come. An invitation with
  no day yet asks for the day, or is booked as "the day still to choose" (it was refused,
  quoting a day already past, while the page said "Saved"); a stage already booked for a day
  keeps it.
- **A job that runs in a chat of its own puts its results on your page itself.** A search
  finished its ten jobs, but was told to ask the chat that answers your page to show them, and
  a chat in the cloud cannot message another one, so the jobs never appeared. It now saves its
  work and then brings the page up to date.
- **Two chats can never undo each other's work on your page.** Every page update first takes
  in what the other chats have saved, so a finished search can no longer hide a finished
  draft, and the reverse. Where it cannot, the page is left as it was.
- **Bringing your page up to date writes only what changed**, not all of it every time.
- **The chat that answers your page stays quick.** It handed over to a fresh helper only at a
  check-in the morning brief never made, so one helper ran for days and re-read some 535,000
  tokens at every step. Now a page update by that chat, the brief's included, hands over at
  its next quiet moment once a day has passed or its history has grown by 200,000 tokens, never
  while a job runs, and at most once a day.
- **Saving is one quick step in the background, after your answer.** Saving your work took a
  chat about fourteen steps and, at times, held your answer for minutes; it is now one command
  that runs once a turn, after the answer is out, and checks your own tests in parallel (about
  41 seconds where it took nearly five minutes). The morning brief reaches you before its notes
  are saved.
- **News is at least three points while the last four weeks have them**, filled from as many
  earlier briefs as it takes, each split into what happened, how to use it and where it is
  from (lines from before 4.8 included), and as many as your screen has room for.
- **Answering someone who wrote to you is quicker.** Claude logs their message, works out what
  kind it is, checks its draft and puts it on your page in two steps instead of about fifteen.
  Work Claude starts from something you said in a chat shows on your page exactly as if you had
  asked there.
- **A message you paste in from someone else is never taken for your own feedback.** "Please
  don't use my work email" in their message no longer changes how Claude writes for you.
- **Nothing Claude saves is lost when a check fails.** Work that could not be saved to your
  main copy (its check failed, or two chats saved at once) now waits on its own branch on
  GitHub, and the next chat or brief brings it in; before, a cloud chat's work could vanish
  when it ended. A page update never throws away a merge being settled, and waits while a save
  runs.
- **Well-known employers are never wrongly ruled out as public bodies.** A posting that
  mentions public-sector clients or a regulator no longer excludes a bank or a consultancy you
  target.
- **A rule you write under a request is kept.** "Draft a reply to Juno's message. Keep it
  short." no longer loses the "keep it short".
- **A job chat never finishes a job another chat has taken on**, and its next job gets its own
  steps.
- **A resume fitted to its page always passes its own check.** Filling the page to its last
  line put text within the margin the check fails ("text near the edge"), so a resume reported
  as fitted was then turned back; filling now stops before that margin.
- **A search follows your rules all the way to the list.** Jobs from employers' own career pages
  follow your search window too, so a posting months old no longer reaches your list; a public
  body you have ruled out is caught from what its own posting says it is, even when it is not
  on your list of names; and when you ask for ten jobs you get ten that pass every rule, or
  Claude tells you how many it found.
- **Match scores no longer bunch up at 100.** A posting that only names your skills now tops
  out below 100; a contact there or an earlier interview is what takes a role to 100. Scores
  of 90 or under are unchanged.
- **You can see who each person is.** People added from your LinkedIn export came in with no
  employer, so a follow-up list showed only first names and "first wrote 10 Sep". Your next
  export fills in each one's employer and title where their record has none. Until then,
  someone with no employer on record is shown by name alone, never "Name at" with nothing
  after it, and a row about them says "Employer not on record".
- **Today says what the person last said** ("They said: ..."), in the page's normal size,
  rather than only when it was due. Their words are kept with their address, readable by you
  alone, never in the page's shared data.

### Every audit finding, and what became of it

453 findings: 367 fixed, each with a test that failed before its fix; 21 already fixed earlier this release (commit given); 46 merged into the fix of another finding (named); 19 not a bug, each with its evidence in the outcome table. Nine more, below the tables, came from the chat-only report and the release's own review. None is left open.

- **Chat and work** (37). fixed: 1, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26, 27, 28, 29, TMB1, TMB2, TMB3; already fixed: 2 (8ca4480), 3 (8ca4480), 4 (8ca4480), 25 (c5804e0); merged into: TMB4 (into chat_work-10), TMB6 (into chat_work-1), TMB8 (into chat_work-23); not a bug: TMB5, TMB7.
- **Contacts** (52). fixed: 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52; already fixed: 1 (1450034), 2 (1450034), 22 (1450034).
- **Contacts, second pass** (30). fixed: 2, 3, 4, 5, 6, 7, 9, 13, 14, 16, 17, 18, 19, 22, 26, 27, 29, 30; already fixed: 1 (1450034); merged into: 8 (into contacts-9), 10 (into contacts-17), 11 (into contacts-23), 12 (into contacts-28), 15 (into contacts-16), 20 (into contacts-34), 23 (into contacts-33), 24 (into chat_work-2), 25 (into chat_work-5), 28 (into chat_work-1); not a bug: 21.
- **Interviews and time** (33). fixed: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, top30-14, top30-15, top30-16, top30-17, top30-29.
- **Jobs, drafts and the brief** (49). fixed: 1, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 21, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38, B1, B3, B4, B5, B7; already fixed: 2 (bc02b42), 20 (ba9219b), 27 (ba9219b); merged into: 11 (into engine-2), 22 (into jobs_brief-8), 36 (into jobs_brief-5), B9 (into jobs_brief-34), B10 (into jobs_brief-16); not a bug: 39, B2, B6, B8.
- **Documents** (26). fixed: 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 14, 15, 16, 17, 20, 21, 22, 23, 24, 25, 26; merged into: 9 (into jobs_brief-35), 13 (into contacts-5); not a bug: 12, 18, 19.
- **The page, Settings and speed** (49). fixed: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 29, 30, 31, 32, R2, R3, R9, R14, R17; already fixed: R12 (ba9219b); merged into: R5 (into shell_settings-24), R6 (into shell_settings-23), R7 (into shell_settings-22), R8 (into shell_settings-31), R10 (into shell_settings-18), R13 (into shell_settings-7), R15 (into shell_settings-19); not a bug: 23, R1, R4, R11, R16.
- **The engine** (39). fixed: 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 23, 25, 30, 31, 32, 33, 37, 38, 39; already fixed: 10 (6024d63), 26 (bc02b42), 28 (ec4831d), 29 (df8c00e), 34 (58dbece), 35 (6024d63); merged into: 18 (into contacts_chat_2-3), 19 (into jobs_brief-37), 20 (into contacts_chat_2-3), 21 (into contacts-13), 22 (into jobs_brief-35), 24 (into jobs_brief-37), 27 (into jobs_brief-4); not a bug: 36.
- **Robustness** (22). fixed: 1, 2, 3, 4, 5, 6, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21; merged into: 7 (into shell_settings-1), 8 (into interviews-5), 11 (into shell_settings-4); not a bug: notes.
- **Journeys** (25). fixed: 1, 3, 5, 7, 8, 10, 11, 13, 14, 15, 16, 21, 22, 23, 24; already fixed: 2 (1450034), 12 (006d975); merged into: 4 (into interviews-5), 6 (into interviews-7), 9 (into interviews-1), 17 (into jobs_brief-25), 18 (into jobs_brief-28), 19 (into contacts-21), 20 (into jobs_brief-29); not a bug: working.
- **Drafts in their own chats** (6). fixed: 2, 4, 5; already fixed: 3 (54de8a4); merged into: 1 (into engine-2), 6 (into chat_work-7).
- **Stranger audit A: the page** (18). fixed: X-3, X-4, X-6, X-8, X-12, X-21, X-24, X-25, X-27, X-44, X-49, X-56, X-57, X-58, X-64, X-65, X-78, X-84.
- **Stranger audit B: the brief** (18). fixed: X-1, X-9, X-10, X-11, X-18, X-23, X-33, X-37, X-38, X-42, X-43, X-50, X-66, X-68, X-69, X-70, X-72, X-81.
- **Stranger audit C: saving and updates** (20). fixed: X-2, X-13, X-15, X-22, X-26, X-28, X-30, X-31, X-32, X-34, X-35, X-36, X-39, X-45, X-46, X-52, X-54, X-62, X-71, X-75.
- **Stranger audit D: setting up** (16). fixed: X-7, X-14, X-20, X-29, X-40, X-53, X-55, X-59, X-60, X-61, X-67, X-73, X-79, X-80, X-82, X-83.
- **Stranger audit E: markets and documents** (13). fixed: X-5, X-16, X-17, X-19, X-41, X-47, X-48, X-51, X-63, X-76, X-77, X-85; not a bug: X-74.


- **The chat-only report** (4). S1, the page never made in a chat-only search: fixed (stranger
  audit A). S2, updates not landing: not a bug, they landed every day. S3, the brief silent in
  an existing chat: fixed (stranger audit B, the brief pushes its headline from its own chat).
  S4, improvements never started: fixed (stranger audit C, they start by themselves or the
  chat is held until they do). The first attempt's later rounds, built on an older version,
  were carried over where they still applied and are not shipped as they were.
- **Merging all of the above** (5, found by the release review): a "said once" record that
  reopened a finished setup, a job chat taking updates part way through a job, To do not
  saying how many more people need you, start saying one thing twice, and a batch member's
  question hidden behind its lead's progress: all fixed, each with a test.


## [4.8.0] - 2026-11-02

### Changed

- **Your brief's news is never empty, and each item says how to use it.** A quiet day used to
  bring "Quiet week" and hide the News panel. Now the brief always brings three to five items:
  what is new since the last one first, and when that is thin, the freshest from the last week
  and then the last month that it has not sent before, about your employers, your targets,
  your field, your market and your right to work (a search in a month's first week no longer
  asks for that month by name, which found almost nothing on the 1st and 2nd). Each item ends
  in what to do with it: a
  point to raise on a call, a question for an interview there, a reason to write to someone.
  If the search cannot run, the last brief's items stay, marked with their day, and the page
  shows them with the day they were gathered.
- **Today on your Brief is the one most pressing thing, with what matters about it beside
  it.** An interview, call or test happening today comes first (an interview before a call),
  then an interview tomorrow, then one inside your prep window with no prep yet, then what has
  rolled over (someone waiting on a reply first), then what is due today. Beside it: the
  questions an interview is likely to bring, or who the person is, how late it is and whether
  a draft is ready, each on its own line with a small dot. It can be in Next three as well. When Coming up's only booked thing is
  the one Today shows, it lists what is due next instead of an empty strip.
- **News reads as tidy points**: what happened, then on a quiet grey line what to do with it
  and where it is from, with no bold or underlines, and the panel is never cut off.
- **The weekly bars are clearer**: proper bars on a baseline, each labelled with the date its
  week starts, this week's the strongest.
- **Fold the side menu to its icons** ("Icons only", at its top) for more room on a laptop;
  each name still shows on hover, and the choice is kept on that device. Icons are now sharp
  at every size.
- **Your progress fits its panel at any width**: two by two on a phone, four across
  otherwise, and with the weekly bars beside the numbers when it has a whole row, instead of
  empty space to the right or squeezed numbers.
- **Every screen tidied**: the spinner beside "Claude is on it" was a thin line, a closed
  posting's card had two rows of buttons, the resume card touched the card above it, first
  notes were in smaller text than follow-ups, and "Prep ready" sat out of line.
- **Refresh always says what it did.** With today's data already on the page it checks again
  for free and now says "Up to date" instead of changing nothing you can see.
- **The moving line under the header glides** while an update runs, instead of stuttering on
  a busy page.
- **Today and tomorrow stand out at a glance in green and gold** on the Brief's two-week strip
  and on the Coming up screen, where their day headings carry a small dot. Never red, which
  read as a warning.

### Fixed

- **The brief brings your page up to date again.** On a busy search its instructions ran past
  their length limit and were cut, and the cut fell on the steps that publish a newer page and
  bring its data up to date, so the page could stay days behind. Only the phone message is
  shortened now; the steps are never cut.
- **On Windows, two research notes saved at the same moment both land.** Windows refuses a
  lock for a moment where other systems say it is taken, and one note was lost.
- **One person is shown once in the Brief's lists.** A reply owed could appear twice below
  Today (Today's one thing may also be in Next three, on purpose).
- **The brief's news, fixed from the release review**: a link sent up to four weeks ago is not
  sent again; carried news keeps the day it was gathered and ends after four weeks; running the
  news step twice in a day keeps that day's news; a test due today leads Today as itself, not
  as its interview, which stays in Coming up.
- **Refresh says when your Claude allowance stopped it**, instead of "Up to date".
- **Today's late follow-up with a draft ready opens the draft**, not the person's page.
- **From using the app as a tired job seeker would** (every change below was found that way):
  - A message already drafted opens from To do, Contacts and the person's page, and is never
    drafted again on your allowance; "I sent it" counts everywhere at once, and a note marked
    sent is no longer asked about.
  - Draft this works in one tap: "No, draft it" is chosen, and the posting's own questions
    are optional.
  - To do opens on what is late or due today; setting-up cards wait below. A card hidden by
    mistake comes back from the end of To do.
  - Add to calendar, in words, on an interview's To do card and in its prep.
  - The job bin says what its reason changes ("Fewer jobs outside your field from now on");
    what to avoid can be changed in Settings, in the panel now called "Change the search" like
    its button.
  - Take a break from the brief's bell, for one week, two, or until a day you choose.
  - A draft that needs a fix says so on its card, not inside More.
  - A person's page says where things stand in words, shows the conversation and the draft,
    and its back link names where you came from.
  - Jobs to look at is one number everywhere, and a closed posting is never offered as new.
  - Plain words: "UK time", "Posted too long ago", "Start" for a new person, "Messages" titled
    Messages, and an empty box asks to be filled in.
  - On a phone, a message's close button stays on its line, and Chat's footer clears the tab
    bar.
- **A stage you finished reaches your tracker by itself.** When an application's record marks
  a stage done (a test taken, an interview held) after the tracker row's last note, the
  morning brief writes it onto the row too, so nothing reading the row thinks it is still due.

## [4.7.0] - 2026-11-02

### Fixed

- **Your page shows what is new without you doing anything.** An open page could stop
  hearing about new data without saying so: it kept saying "Connected" over a brief days old,
  and Refresh did not reload it. Now it checks for anything new whenever you come back to it
  and every few minutes while it is open, and Refresh shows what is already saved at once.
  Refresh only uses your Claude allowance when your data is from before today, and then shows
  it with the same small gauge every other ask has.
- **A new version reaches your page by itself.** When an update changed the page, only a chat
  you opened yourself published it again: the morning brief was told never to, so a page could
  stay several versions behind. The brief now publishes it again first, and an open page
  reloads itself to the newer one.
- **The brief's opening shows on your Brief again**, and a tip for your first search, first
  application or first interview is never shown to someone well past it.

### Changed

- **Your brief's news watches what moves your own search, in your words.** It used to search
  the same five kinds of news for everyone (your right to work, your market, your country's
  interest rates, your target employers and the employers you are in touch with). Now it
  searches the employers you are in touch with, then a short list written for you from your
  profile: a pay deal, a rule change, your local market for your kind of role, whatever
  actually moves your search, each as often as it really changes. Edit the brief shows the
  list: add something in your own words and say how often, stop watching anything, or bring
  it back, and Claude never adds back what you took off. What you turned off before stays
  off. When your profile changes, the list is written again, keeping what you added.
  Profile upgrade: brief-watch.
- **Today on your Brief is what comes next today.** A call or a test due this afternoon leads
  the panel, ahead of an interview later in the week, and the two-week strip marks today's
  things in red and tomorrow's in amber.
- **The Brief fits your screen by what really saves room.** Nothing is hidden beside empty
  space; on a shorter screen Today's likely questions give way first (never below two), and
  Waiting on you and Jobs lose an item only when the window still cannot fit them.
- **Your settings decide what the app used to fix for everyone.** Settings has how early your
  next interview leads your Brief (a week before, unless you choose 2 days or two weeks) and
  when calendar reminders come (an hour before, unless you choose 15 minutes, the day before
  or none). The days on the Brief's two-week strip are in your own language.
- **An interview is saved with what it is, how long it lasts and its time zone**, from the
  invite, so Coming up never guesses them from English words: a stage written in French or
  German gets its length and kind, and a time zone like IST, which three countries use, gives
  no time rather than a wrong one.
- **Names your own checks might have used were retired**: `brief.CENTRAL_BANK`, `brief.BANK_DECISION`, `brief.EURO`, `brief.COUNTRY`, `brief.LANGUAGE`, `brief.NEVER_OFF`, `brief.country_name`, `brief.rights_term` and `brief.target_names`. The brief no longer decides any kind of news for anyone, so its tables of central banks and countries went with the fixed searches.

## [4.6.0] - 2026-11-02

### Added

- **Coming up: everything booked or due, in one place.** Interviews, online tests, calls you
  booked with people, the closing day of anything drafted and not sent yet, and anything you
  add yourself with Add something, by day. Follow-ups stay in To do, so nothing here nags.
  It replaces the Interviews screen: By day shows everything in order (tap an interview to
  open its prep; each says whether its prep is ready), and Interviews shows each one's card.
  A time written in another zone shows on the day it falls for you.
- **Add anything to your calendar in a tap, with nothing connected.** The calendar-with-a-plus
  on each item opens Google Calendar or Outlook filled in, saves a small file for Apple
  Calendar or any other app, or copies the details. Your last choice comes first next time,
  and Add all puts everything in at once with a reminder before each.
- **A call's time shows on the person**, in your own time zone, where Claude wrote it down.

### Fixed

- **Your news fits your country and your field.** It searched "data and analytics" for
  anyone whose profile did not list sectors, gave seven countries no central bank and named
  some by a code. It now uses your own country, city, field and the employers you watch,
  leaves out what your profile does not say, and checks the slow-moving news (interest
  rates, work-permit rules) once a week instead of every morning, which saves searches.
- **Adding something on Coming up is never refused** as "no longer on the page".
- **Old news no longer promises a next brief** that may not be coming.

- **Buttons no longer flash dark in Safari.** Every button a section showed faded in from the
  text colour over a moment, so its words could not be read; a button now changes colour
  only under the pointer.
- **Refresh brings your page up to date.** It only reloaded the same saved data, so a page
  opened from the sidebar went on saying "yesterday". It now asks Claude to take any update
  and write today's data, and the line under the header says when that is under way.
- **Your morning brief runs whichever chat it lands in.** When its chat was deleted, the
  brief woke a new, empty chat each morning that had no copy of your search, and stopped.
  It now gets the copy first. Briefs set up before this get the fix by themselves on the
  next daily tidy-up.
- **The work button at the top opens Claude's work on the Brief.** It did nothing there.
- **A job's time counts from when Claude started it.** Work asked for yesterday and started a
  minute ago said "about 29 hours so far".
- **Work you answered says so.** It said "Not picked up yet · Asked yesterday"; it now says
  your answer is with Claude, and while a new helper chat is starting, it says that.
  "Minutes left" shows only once something has started.
- **Each week of the Brief's chart says its count** when you point at it or tap it.
- **The Brief counts an interview with no date sent.** It said "1 interview" beside an
  Interviews tab of 2.
- **News reads in points**, as Today does.
- **The rules you have taught it stay one of each, by themselves.** A rule you say again
  replaces the older copy, keeping everything it held. Where a new rule may undo an older
  one, Claude judges it as it records it and puts the older one away only when it plainly
  reverses it; only where it truly cannot tell, and it matters, does one question reach your
  page, and never more than one at a time. Adding an employer to the ones that are out no longer
  reads as undoing the others. Rules made before this are tidied once, in the background.
  Nothing is deleted: a rule put away can be brought back. Profile upgrade: `learned-tidy`,
  `learned-review`.

- **Two asks a minute apart both reach Claude.** The second was folded into the first and
  could wait until something else woke Claude.
- **A job whose chat stopped starts again by itself, once**, and says so on its card; a
  second stop waits for "Ask Claude again". The morning brief also picks up anything still
  waiting, so nothing sits until you next tap.

- **Updates arrive with nothing for you to do.** Your page and your copy were only brought
  up to date when a chat ran, so a page opened on its own could stay a version behind. Now:
  every chat checks for the day's update on its first message of the day, even one left open
  for weeks; the chat that looks after your page checks each time it wakes; and where your
  brief does not run every day, a silent daily upkeep does it before you are up. Nothing is
  asked and nothing is said.
- **No pile-up of old scheduled tasks.** Each time the chat that looks after your page renews,
  the brief moved with it and left a switched-off copy behind; that copy is now removed.

### Changed

- **The Brief says each thing once, and fits your screen.** Today holds the interview you
  have this week, with your prep and the questions it is likely to bring; Coming up shows
  your next two weeks at a glance; Next three, Waiting on you and Jobs each leave out what
  another part already shows, so one interview or one person is never three tasks. Jobs
  lists only postings that are new, the same number the menu shows. Your numbers say what
  share of applications reached an interview, and how this week compares with your usual.
  Lists show more where there is room and fewer on a short screen, so the Brief fits one
  laptop screen, and a phone reads it in the order a day is acted on. Tap a busy day on the
  two weeks to open it, or a free one to add something to it.
- **What's new says which version you are on** and links to every change.
- **Your resume for no job in particular is one tap from Jobs**, and when you have none yet
  its card offers one. A role you apply for still gets its own, fitted to it.
- **"How updates arrive" is gone from Settings.** Holding updates back only kept fixes from
  you. If you hold them already, the setting stays until you let them in; you can still ask
  Claude in a chat to hold them.

## [4.5.1] - 2026-10-31

### Fixed

- **A morning brief whose chat was removed runs again by itself.** In the older set-up every
  scheduled task ran in one shared chat; once that chat was gone, the brief woke a new empty
  chat each morning with no copy of the search and could only say it could not start. The
  daily tidy-up now moves the brief into the chat that answers the page (a new task there,
  the old one turned off, never deleted), and a brief back from a break runs in the shared
  chat rather than a new empty one.
- **Moving everything to another time zone moves the job round too.** Only the last task's
  change was kept, so the job round went on running at the old zone's time.
- **The Brief's numbers are never cut off.** On a laptop screen "How far they got" was half
  hidden and "Since the last brief" not shown at all; the panel now grows to fit.

### Changed

- **The README is a third of its old length**, with pictures and a walkthrough of the 4.5
  page.

## [4.5.0] - 2026-10-30

### Fixed

- **A chat no longer asks you to allow every write to your page.** Claude Code read the names
  of the files a chat writes your page from ("part~jobs~1.json") as possible disguised
  Windows names, so each write was a safety check only you could allow, one at a time, and no
  setting could cover it: a new chat asked about 50 times, and a job's own chat asked too.
  The files are named so that never happens.
- **The line after an update gives your page's link** ("Your page is up to date: <link>").
- **An update never waits on a chat that has stopped.** A chat with the update puts your page
  up itself when the chat that answers it has been quiet for an hour, and publishing clears
  the "update waiting" notice. The check is asked for once, not twice.
- **Work Claude has picked up says "Starting"**, not "Waiting to start", and the step it is
  on shows a clock in seconds that ticks on the page, as a chat does.
- **No more "Taking longer than usual".** A job past its usual time shows how long it has
  run; only one that stops checking in gets a warning. "Claude has been told" goes once the
  job has started.
- **A finished job says what is ready in one short sentence**, with a bin that puts it away.
- **Prep asked for after an interview's day has gone is for what comes next**, never the
  stage you already had.
- **To do groups like items into one card**: follow-ups, replies and the like, five shown and
  the rest one tap below. Someone who has not answered two messages is closed, never offered
  a follow-up to draft.
- **Your resume's card says one thing to do**: out of date, it offers a fresh one first.
- **The News card says when it was gathered**, and that it is old when it is.
- **LinkedIn is checked quietly.** Once it works on a computer, the page checks again only
  weekly; when you are signed out, it opens LinkedIn's sign-in for you, once a day, and says
  you can close that tab once you're in.
- **A finished job's own chat is archived as soon as its work is saved**, not at the daily
  tidy.
- **The page fills the screen it is on**, however wide: no more empty sides at full screen.
- **A recorded reaction says to save it with the turn's work**, so a cloud chat is not held
  at its end, and a cloud chat takes itself off the pull request it opens.
- **Find jobs and Find people ask how many**, a few by default: the best 10 jobs (or 25, or
  every one that fits, up to 60), and 5 people (or 10, or 20). A search no longer leaves
  hundreds to wade through.
- **Resumes asked for together are one job in one chat**, faster and cheaper than one chat
  each; one asked for later starts alongside straight away.
- **A job's own location decides where it is open.** An employer's office tags passed a US-only
  role as a Canada one; and a posting up for months says so on its card.
- **A job a chat finds you can't take leaves the list**, and stops counting on the Brief.
- **Work that did not finish says "Stopped"** and can be put away; waiting work starts as soon
  as the job before it ends.
- **"Tweak" is now "Edit"**, and its "Something else?" box is open, ready to type in.
- **A practice interview is a clear session**: an empty box to start, "End practice", and one
  line left when it ends.
- **The Brief opens on short points, the news reads whole, the bars say what they are**, the
  counts read right ("1 interview", "people replied"), and how far applications went opens in
  place.
- **Contacts say who someone came through**, dates read as dates, the steps show as one row,
  and nobody in a hiring process is offered a referral ask.
- **Settings**: your search lists show as chips with short place names; the brief has a time
  picker and a time zone you can change, which moves your other scheduled task with it; the
  LinkedIn download has nothing to tick and shows in Claude's work until it is read; each
  "Left out" rule shows what it left out; Help's questions open the chat bubble where you are;
  What's new has no Undo; and what you have taught Claude has a "?"-style note and a "Tidy
  these up".
- **A long prep scrolls properly on a phone.**
- **The chat that answers your page renews itself once a day**, at a quiet moment, so it
  never grows slow and dear; a job's own chat is archived as soon as it is done.
- **The page offers to pin itself**, on the Brief and while your first search runs, with Pin
  it and Not now. A Not now comes back a month later, three times at most, and once it is
  pinned it never asks again; Settings keeps the button. "Something looks wrong" offers, once,
  a link to suggest a fix for a future update.
- **Tips are in plain words** ("Tap the bin on any job that's wrong for you and say why").
- **A follow-up on an application keeps its own card in To do**, with its Done button; only
  follow-ups to people, replies and people to close share a checklist card.
- **The daily check no longer calls ordinary words a leak** ("Visa", "Fetch"): it reads your
  copy's whole history before deciding.

## [4.4.0] - 2026-10-30

### Fixed

- **A ruling on where a remote posting is now holds only there.** "Based in the US only" on
  one board's copy no longer rules out the same role listed for your own country elsewhere.
- **A search past its job sites says which step it is on**, not "taking longer than usual"
  while it reads and scores what it found.
- **An interview time written in CST, AST, NST, AKST, HST or their daylight forms** shows at
  the right time on the page instead of in your own zone.
- **The bin on a To do row hides only what the chat will close.** "Not interested in this
  employer" keeps the rows of people there you are already talking to, and "Already in touch
  another way" keeps a reply you owe.
- **An interview ended on the page shows again** when a chat later books a new stage for the
  same application.
- **Safari's screen reader reads "Needs fixing:" and "Suggestion:" as words of their own**,
  not run into the next word.
- **The page's saved data is written with the same line ends on every computer.**
- **Chats no longer squeeze their history at 200,000 tokens.** The cap made a chat on a
  1M-window model forget its work every few steps; Claude Code's own default, the model's
  whole window, holds again, and the security guard refuses the cap coming back. A chat
  already open keeps its old setting until it is started again.
- **Work a chat does for the page no longer stops at "Allow Claude to edit this artifact's
  data?"**, which brought the chat to the front over the page at every write. Writing the
  page's data and comments is pre-approved; publishing or deleting a page still asks.
- **The bin on a To do row takes the row away as you choose**, with the person's other rows.
  "Not interested in" an employer said so and the row stayed until a chat got to it.
- **Contacts counts as needing you only who does.** A follow-up you could send is counted
  apart ("4 follow-ups you could send"), never as someone waiting on you, and a call booked
  a season ago no longer counts as one to prepare for.
- **The page no longer calls a search that is still running "Stalled"**, or blames your
  plan's usage limit. A search is timed by how long its job sites say is left, slow work
  says it is taking longer than usual and that Claude is still on it, and Try again shows
  only when the work has really stopped.
- **Something you ask for in a chat shows on your page while Claude does it** ("Claude is
  busy in your chat").
- **Big jobs run in a chat of their own** (a search, drafts, interview prep, a networking
  run), so the chat that answers your page stays free for every tap.
- **Saving your work no longer holds up the page.** The final check runs in the background
  and runs your own tests once instead of twice; the page says "Saving your work" meanwhile.
- **An interview's time is kept on the interview.** A time given in a chat, an invite, a
  message or a contact's note is saved on it, so the page shows the time instead of "time
  not set", and you are never asked to add it yourself.
- **A page made before 4.3 moves its records to their new names by itself** the first time
  its chat wakes, so the first changes after the update are no longer refused.
- The round no longer spends about five seconds working out the line about waiting
  improvements on every call; it is worked out once and again only when your profile or
  saved files change.
- A role ruled out as a remote posting ("Remote (Canada)") now stays ruled out when the same
  role appears on another board, whichever place that board names, and the early filter and
  the round now agree about it with or without the place.
- The interview pack asks "Which team is this for?" only when the employer really has
  another posting for the role, and lists the other postings, not the one the call is for;
  the same role on two boards counts once, a posting past its deadline is left out, and a
  single other posting is enough to ask.

### Changed

- **A release's Windows check runs in three parts side by side**, so the slowest set-up
  check finishes in about a third of the time it took.
- **Each screen says when Claude is working on it**: "Claude is on it: ..." at the top, or
  how many things, with See how it is going a tap away.
- **Find jobs and Find people never start a second run.** While one is going the button
  becomes what is going ("Searching now", "Finding people"), and a tap shows it.
- **Find people takes a note in your own words**, as Find jobs does; left empty it looks at
  the employers you want.
- **Finished work says Done**, with no bar beside it, and folds itself into "N finished" a
  minute later, with nothing to press.
- **The bin on a job or draft is a row of short choices**, Too old among them, and only "No
  more from" an employer turns that employer down.
- The progress bar's shine glides instead of stepping.

## [4.3.0] - 2026-10-29

### Added

- **A Brief page, your home screen.** Your day at a glance in a few panels that fit one
  laptop screen: what is booked today (with its prep a tap away), the brief's next three
  steps, who is waiting on you by name, the best new jobs with their scores, news that
  matters to your search with its sources, and your last 30 days in numbers with a small
  week-by-week chart. Every line opens what it is about. A short tip sits underneath, and
  Tweak the brief is at the top. The brief's own text is formatted properly: bold stays bold,
  sources are links, and file names and commands never show.
- **Your profile is a page of its own**, the first thing in Settings: your experience,
  skills, education, certificates and resume, each changed where it shows.
- **Names open the person.** Tap a name in To do, a message or Contacts and see everything
  about them: what was said, what is owed, where they work.
- **A bin on every person**, with the usual choices: don't contact them, not interested in
  that employer any more, already in touch another way, or hide it for a week.
- **More job filters, that work**: how well it fits you, when it was posted, closing date,
  work style, pay, someone there you know, where to apply, and whether it is drafted. The
  filter panel is wider and nothing in it is squeezed.
- **Add a job** asks who sent it with a name you type (your contacts are suggested as you
  type, and anyone else is taken as written), and says "checks how well it fits you"
  instead of "scores it".
- A **full screen** button on a computer, and the app is named after you ("Morgan's job
  search").
- **A short note every morning, on from the start.** What is due today, and news that
  matters to your search, on your Brief: set-up turns it on, and a copy set up before gets it
  by itself (Profile upgrade: brief-daily). The bell on your Brief changes it: every day by
  default; weekdays, other days, another time or off from the same
  bell or from Settings, which open the same choices. It runs in the chat that already answers
  your page, so no chat is made for it. Where your page is answered from your computer, the
  brief still comes with the computer off: the same tap opens Claude's helper in the cloud,
  and you press Send there once.
- **Big jobs run side by side.** A job search, a networking run and an interview prep run at
  the same time in Claude's one helper (three at most, an urgent one more), and replies,
  tweaks and Chat never wait behind them. No new chat is made for any of it.
- **Claude's work says where each thing stands.** What is running, and what waits its turn
  once three big jobs are running ("Next", "Starts as soon as one of the 3 jobs running now is
  done"); the pill at the top names what is running ("Finding jobs · 1 waiting"); a running
  bar moves and waiting work breathes.
- **Your page reads LinkedIn profiles itself, in the Claude app on your computer.** Open it
  there once: it asks to use Claude's browser, checks you are signed in to LinkedIn, and from
  then on reads each person networking picks (their profile, then their Experience, Education
  and recent posts) by itself, at no cost. When it is done, one tap, Write my notes, has Claude
  rewrite every note from what it read, in one go. Signed out, it says so, opens LinkedIn for
  you, and checks again when you come back; LinkedIn's own check stops reading until the next
  day. Rather not? "I paste them" under LinkedIn in Settings, or the bin's Never, holds on
  every device; on a phone, Send screenshots instead.
- **Updates show like an app's**: a moving line under the header while the newest version is
  on its way, and the page refreshes by itself when it is ready.
- **Old chats tidy themselves away.** A copy that updated through several versions could carry
  a chat for the brief, a job round chat, helpers since replaced, and chats made for one long
  job. Once a day the chat that answers your page archives the app's own chats it no longer
  uses (kept, read-only, never deleted, and brought back if you ask), and moves an older brief
  into itself on the same days and time. Your own chats, a chat a schedule still uses, a live
  interview's chat and anything not yet saved are never touched.
- **Your helper says what it is for** when it starts, under a short name ("Job search
  helper"), and Settings says it too; if it is ever closed, your page offers a new one.
- A new chat says once, in one line, that another chat looks after your page, and never again.
- **One tap where a chat was needed**: bring back the old chats Claude tidied away, and pin
  your page to your sidebar, each from a button in Settings.

### Changed

- **Seven places instead of eight.** Brief, To do, Jobs, Contacts and Chat, then Interviews
  and Settings. Jobs holds a role's whole life (Found, Drafts, Applied); Contacts holds the
  people and the messages to send them; your numbers moved to the Brief.
- **To do starts with five.** What needs you today comes first, five at a time, with the rest
  of today behind "Show N more" and anything not due yet behind "Coming up". The count at the
  top, the badge and the cards now agree (one card, one thing). Each card says where it lives
  ("Open in Jobs", "Open in Contacts") in its top line and opens that exact job or person. A
  question about a note to someone is a message, not an application. The tour offer is one
  line under your next interview.
- **Contacts opens on who needs you**, with everyone else one tap below, never behind a
  filter left on. A follow-up more than two weeks late is a conversation gone quiet, and a
  connection request nobody has accepted is nothing you can act on: neither counts as needing
  you. The count at the top matches the list.
- **Settings is what you would change**: you, your search, your brief, the look, LinkedIn,
  help and your data. How the app runs (where long jobs run, updates, suggestions) is folded
  at the end; the usual settings suit nearly everyone.
- **Nothing asks where Claude should work.** Work from your page goes to the one chat that
  answers it, cloud or computer, so the "Where long tasks run" setting is gone (it could send
  work to a chat that was not listening). Setup no longer asks whether you will use a computer
  too, since the answer changed nothing; Settings no longer suggests a second helper when a
  chat in the cloud already answers your page; and an interview no longer offers a separate
  chat for its employer. Its prep stays on the Interviews screen. A campaign chat started
  before this keeps working.
- **The Brief's next steps name the page's own buttons** ("Find new jobs: Jobs, Find jobs"),
  never a command to type, and tips point at Tweak, the bin and Add a job.
- **Windows is checked on every release, and every week**: the set-up on a Windows computer
  runs on each release before it goes out and once a week on its own, free, and never on an
  ordinary change. The page's own browser tests now run on every change too, and every suite
  runs in parallel workers, so a release's checks take minutes rather than an hour.
- **Every release is checked where people actually open the app**: the page in Safari's
  engine (the Claude app on an iPhone), Firefox, a Mac's and Windows' type, a device set to
  French or German and the far time zones; the rest with the clock a month, three months and
  over a year on, in the far time zones, from a folder with spaces and accents, and on the
  newest Python. Two checks, free, on releases and weekly only (`tools/everywhere.sh`).
- **The README and Start here speak in the page's buttons**, with a walk through the page
  and the Brief on its own; Chat is for anything else.
- **Size**: three sizes. Standard is what Small was, and is the default; Larger is what
  Standard was; Smaller is one step smaller again. The old, oversized Larger is gone. **Phones too**: the page is drawn smaller on a phone, so a screen holds two
  or three jobs instead of one, and every button keeps a full-size tap area while being drawn
  the size its words need.
- **Jobs read top down by their number** (75 or more is a strong fit; hover a number to see
  what it means). The number is a small coloured badge beside the title, so no line of a card
  is pushed in, and "Still open" no longer carries when it was checked (hover it to see).
- **Lists look like lists.** Each job, person, draft, message and To do card is its own soft
  rounded row, a small gap from the next; only a row's main action is filled, the rest are
  quiet. A state is a small tinted pill ("Replied: your
  turn", "Drafting"). A job's face says what decides a look (pay and a near closing date);
  whether its link was checked lately is under More.
- **No coloured bars down the side of cards.** What needs attention is said on its own line
  and in the card's state pill.
- **Copy sits in the corner of each message**, as on a code block, and its words fill the
  bubble; "I changed it first" shows it opens.
- Links that are buttons (See the posting, Open in Jobs, Show them) wear a quiet grey
  underline; the rose is for links inside sentences.
- Contacts' heading is two lines: what needs you, with Got a message? under it and Find
  people at its right.
- On a computer each screen sits in the middle of the space between the menu and Claude's
  work.
- Interview prep, and any full view, fills a phone's screen.
- Searching Contacts finds everyone, including the people folded below.
- **One bin, on every card, and no x anywhere.** Jobs, drafts, messages, people,
  interviews, applications and To do cards all put things away the same way. Where there is
  one answer it is done at once with Undo; where there are several, a short sheet asks: a
  draft (won't apply, already applied, closed), a note (set it aside, or the person's
  choices), an interview or an application (they said no, I withdrew, stopped waiting), a To
  do card about one person (their choices, or hide it for a week).
- A card shows one "?" at most; the line under a checked draft just says Checked, with what
  was checked under More.
- **Each choice in a bin does what it says.** "Not interested in <employer> any more" also
  closes everyone there you have not written to and turns the employer down for future
  searches; "Already in touch another way" keeps them as a route and sets their drafted note
  aside (kept, not deleted); a job set aside for its pay, its place or its field teaches the
  next search about roles like it. Undo puts every part back.
- Drafts and messages to send open on the first five, the rest one tap below.
- On a phone nothing needs two taps any more, and a cost gauge says its words when tapped.
- The finish-your-profile card hides for a week like every other card, and the LinkedIn
  reading card's No thanks is in sight, with Check it works once LinkedIn is open.
- Each person's bin sits in the corner of their row, as a job's does.
- A "?" always follows the last word of its line, on a phone too, and no screen shows more
  than three of them before you scroll.
- **The light look is as light as Claude's own.** White cards on a near-white page.
- **Draft cards are calmer**: one status line, and "your files are not on this page yet"
  said once for all of them, with one button that adds them all.
- **Interview prep reads like a document**: headings, lists, code and tables as they are, an
  "At a glance" card first, and what you sent and the stages beside it on a computer.
- The "?" beside a heading is small and sits in its line.
- The page opens on the Brief (To do while you are setting up), never on Settings.
- **"Set me up" just works.** Give Claude the app's link and say "set me up": it makes your
  private copy, fills it if it is empty and opens your page, with no choices to make and no
  git words.

### Fixed

- On an iPhone (and in Safari) the panel for tweaking a resume or letter opened with nothing
  in it, two pixels tall. It now opens at its full size.
- The filter panel's footer read "Show 13 people null" whenever no filter was on.
- On a laptop in Chrome or Firefox the filter panel opened a little above and left of its
  button, partly over it. It opens just under the button in every browser.
- Two research writers at the same moment could lose one write when the clock had been
  moved: a lock read in the instant before its time was written was taken for a dead one.
- Closing the tweak panel or a detail view after the page had updated left the keyboard
  focus at the top of the page. It goes back to the button that opened it.
- A LinkedIn download with a file over 20 MB (a busy inbox's messages) was refused with "ask
  in Chat", which led nowhere. It now goes in parts and is joined again.
- In the cloud, the connections from your LinkedIn download were gone by the next chat, so
  finding people through them worked once. They are kept in your copy now, and a download
  that was lost is asked for again.
- A profile read that could never be kept was read again every time the page opened; a
  sign-in page now stays waiting and anything else is let go. The browser's own header was
  read as the person's headline.
- The card asking anyone with a computer chat to sign in to LinkedIn never went away.

- **Dates and amounts are written in English on any device**: a phone or computer set to
  French or German put "29 oct." or "60.000" inside the page's English sentences.
- **A message card no longer pushes a phone sideways at large text**: its top line wraps.
- **Saving from the page works on every copy.** What a chat read back from your page never
  carried versions, so its writes to anything already there were refused, and ids with a "~"
  came back with an "@". Every record now carries its own version, the busiest live under
  new names, and a chat's batch of writes stays under the size the tool accepts.
- Contact addresses are kept in a few records, and only the ones that changed are written,
  instead of every one of hundreds on each refresh.
- The newest search is the one that ran last, not the one with the highest number, and
  "posted N days ago" counts on from the day of the search.
- A line you set as your own (how you say you moved) is never refused by the wider rule.
- On the maintainer's own copy, a word in the app's own unchanged files (a company in a
  market table that shares a contact's name) no longer fails the leak scan.
- Short answers to profile questions are written straight in, with no chat started.
- Chat messages no longer show twice; the work pill no longer sticks on "1 done".
- A broken line in the page's styles, which dropped a rule on small screens, is gone.
- "Skip this one" on a reply was refused (the person had been written to); a reply's bin now
  offers only what can be done.
- The footer no longer links to the page you are on.
- Turning the brief on when your page is answered from your computer queued a brief no chat
  could take; it goes to the cloud now.
- Applications that went quiet were closed only by the brief, which is now off until you turn
  it on; the chat that answers your page closes them whether or not a brief runs.
- Each step of the brief's saving is one command, never a chain the safety check refuses.
- Research asked for from the page (an employer's own job board, setup's research) is done the
  way setup does it, not by the researcher for cover-letter facts.

### Cheaper to run

- **No chat reads LinkedIn any more**, whatever browser it has: a chat reading profiles put
  every page into its own context, the costliest part of networking. Your page reads them for
  nothing, and a batch of reads is one rewrite, one wake.

- **A chat kept open for weeks costs far less per tap.** Every chat in your copy now squeezes
  its history at 200,000 tokens instead of letting it grow to a 1M model's million, so the
  chat that answers your page and writes your brief no longer re-reads weeks of history on
  every tap. Nothing to set up.
- **The app never starts a chat by itself, and needs only one.** The page's separate helper
  chat started by the page is gone: it lacked
  the page's tools, made a spare page, and each lapse started another. The page wakes the
  chat that answers it, and only that (which also ends the connector warning). Setting up
  Claude's helper in Settings opens that same chat, which knows what to do.
- Saving in your copy never runs the app's own tests, opens no pull request to watch and
  sets no timer; it is done quietly in the same turn.
- Updates that set themselves up run as one background helper on a lighter model.
- Drafting skips the employer research when it was done in the last few weeks, and writes
  the outreach note inside the final check instead of a separate step. Interview prep reads
  saved research before searching again, and job-site searches run as plain commands.
- The page is published smaller (no comments or indentation in its code).
- Adding every missing file is one piece of work, not one per application.
- Long work on another model runs as a helper inside the chat that answers your page, never
  in a chat of its own, and the day's tidy-up is done once, by the brief or the first tap.

### Removed

- **No chat on your computer is set up or offered**, and the steps for one are gone from
  setup, Start here, the README and every message: everything runs in the cloud, and your page
  does the one thing that needs your LinkedIn sign-in. A chat on a computer someone already
  uses keeps working; it asks only for the LinkedIn download.

- **Names your own checks might have used were retired**: `app_listen.setup_done`, `ats_boards.workday_paths`, `interview_pack.campaign_offer`, `reading.last_browser_read`, `reading.reads_today`, `page_db.where` (now `page_db.can_take`), `place.CLOUD_LINK_NOT`, `place.QUESTION`, `place.TRADE_OFF`, `place.TWO_CHATS`, `safe_name.short_hash` and `scrape_wide.PortalDown`. Nothing in the app used them any more: setup asks nobody where they will work, no separate chat is offered for an interview, and work goes to the chat that answers your page.
- The "Where long tasks run" setting (`work_either`), and unused code elsewhere.
- **A name your own checks might have used was retired**: `app_listen.HELPER_PROMPT`. The page never starts a helper chat of its own any more; your helper is the chat you start from Settings, and it says what it is for in its first message.

## [4.2.0] - 2026-10-29

### Added

- **Your profile, on the page.** Settings opens on what Claude knows about you: your jobs,
  skills, education, certificates and your resume. Add a job, change one, take one off, untick
  a skill or add new ones; Claude makes each change and a fresh resume. It is the pool every
  application picks from, never what goes on each one. A profile with gaps (a job with nothing
  on what you did, no skills) gets a "Finish your profile" card in To do, each gap with the
  form that fills it.
- **A walkthrough that shows you round.** Offered once, it opens each section in turn and
  follows a job from found to applied, then why people matter and where interviews go. Skip a
  step or the rest of it; take it again from Settings, or one part from the **?** beside any
  section's title. Ask the chat "how do I…" and it answers from the same words, with Show me.
- **The plugin: a front door on your computer.** Optional: one line in Claude Code installs
  it, and "open my job search" in any chat there opens your page, or makes your private copy
  the first time. Your copy still holds everything and updates itself; cloud and phone chats
  do not load plugins and do not need it. README, "On a computer".

### Changed

- **Your page wakes Claude by itself.** Something you ask for on the page reaches the chat
  that does the work at once, through Claude's own connector (asked for once), so "Wake
  Claude" and "Start it now" are gone, and no new chat is started for each small thing. If
  that chat has gone, the page starts one fresh helper, never one per task.
- **Running work reads plainly.** Work Claude has been asked for says Starting; running work
  has a Stop button of its own; work nobody has picked up offers Ask Claude again; and when
  something finishes, fails or has a question, a note says so on screen with See it.
- **On a phone, Chat is the tab alone**: no floating button and no panel over it as well.
- **More fits on a phone.** Text a touch smaller, tighter cards and gaps, job cards one column
  wide with the score above the title, and every tap target still full size. Settings, Look,
  has a new **Size** (Smaller, Standard, Larger) for this device.
- **Cheaper to run.** Taps close together wake Claude once, and one tap reaches Claude one
  way, never through the page's comment bell and the helper chat both.
- **Empty sections say what they are for** and offer the next step: Contacts and Messages
  explain why people matter and offer Find people; Interviews says how one gets there.
- **Interview prep is read on the page.** "Read your prep" shows the prep itself in
  Interviews; practising with Claude is a choice beside it, never the only way in.
- **Contacts filter by who they are**: recruiters, referrers, hiring managers and HR, people
  in your field; and search by name or employer on any list longer than a glance.
- **Questions from updates are decided for you** where nothing is lost: notes kept before a
  prep existed are folded in, and you are never asked to paste old messages (your LinkedIn
  download brings them).
- **A cooler, sleeker look**: the light background and cards lose most of their pink, with
  the rose accent kept; on a computer with a mouse, text and controls are sized like the
  Claude app's own.
- **"Side by side" is gone**, and work that was stopped leaves the work list after two minutes.
- **The chat shows moving dots while Claude works**, and the helper chat is called
  "Job search helper".

### Fixed

- A message in the page's chat could be sent twice, and its note showed Claude's own reasoning.
- "Read your prep" showed "arrives with the next update", an empty "The paper" and stages
  with no names.
- One application listed twice in Progress when the tracker held it twice.
- Old work still said "Nudge" for a follow-up.
- Your resume could only be downloaded once something had been drafted; it is in Settings now.
- Try again on work that did not finish never told Claude.
- The tour described a Messages section the page no longer has.
- A question Claude asked mid-task had nowhere to be answered: it now has an Answer button.
- Settings, Your search: changing roles or places always failed, the pay box saved every digit
  run together, and Avoid offered a Change that could not work.
- "Yes, I applied" on "Did you apply?" was refused, Paste their profile failed from both of its
  buttons, Keep waiting on connection requests failed, and Skip on an application's follow-up
  failed.
- "I applied, naming" a referrer now records the referral; what you want to say back reaches
  the reply; a rejection keeps the day you heard; a closed posting is no longer saved as
  something you dislike.
- An applied card links to its posting; a follow-up due on an application shows on its card; a
  thank-you after an interview remembers which interview; a resume made for a contact says so.
- Drafting a reply no longer asks you to paste a reply you already logged; Interviews always
  has I have an interview; a past interview offers I heard back; To do points to new jobs.
- Jobs stays open while the first search runs, and To do and Settings agree on a break.
- The page never guessed a contact's pronoun in its examples.

## [4.1.0] - 2026-10-26

### Changed

- **A skill you say yes to can show in your work, not only on the skills line.** For that one
  application, up to three related bullets may name it, with the same facts and numbers; a
  changed number, a swapped tool or unrelated work is refused, and your profile never changes.
- **Chat from any page**: a Chat button bottom right opens the same conversation as the Chat
  page, so a question never means leaving what you are looking at. Paste, drop or add a
  screenshot ("someone sent me a job", "help me reply to this"), and the chat says what it
  can do. Contacts has "Got a message? Paste it or a screenshot".
- **To do is short again**: follow-ups to several people are one checklist with a Draft
  button each and one to draft them all; "Did your note go?" questions are one checklist; the
  same warning on many drafts is one line naming who it is about; long lists show the first
  few with "Show more". Nudges are called follow-ups, and each says who the person is.
- **Nobody at an employer you turned down fills your To do.** Follow-ups there are hidden,
  with one quiet line saying how many; your brief judges employers nobody has yet, once each.
- **Questions from updates live in Settings**, never in To do.
- **What things cost is a small gauge** of one to three bars, its words on hover, in place of
  "A lot of Claude"; reasons and explanations wait behind a question mark.
- **Where to start is never a hunt**: Find jobs heads Jobs, Find people heads Contacts, and
  Jobs, Drafts and Interviews show a quiet count.
- **A bin on each job** asks what it is: this role, no more roles from that employer, already
  applied, or closed.
- **"They sent me a job"** on a contact, and "Did someone send it to you?" on Add a job: the
  job is linked to them as your way in and your resume can be written straight after.
- **Progress opens on the last 30 days**, with All time beside it, and counts a reply only
  when someone answered you (an imported LinkedIn history had counted every old message).
- **Jobs says whether you applied**: its first tab is "Not applied yet", and each job says
  whether the posting was checked as still open.
- **Drafts holds only what is still to send**; sent ones are in Progress.
- **Message cards are calmer**: a short Copy, Tweak as a pencil on the card, and a waiting
  "They replied" on the contact's own row.
- **Work nobody has picked up says "waiting"**, not "running", and has "Don't do it" first.
- **Your page is a little cooler and fits more on the screen**: half the warmth out of the
  light background, rose kept as the accent, cards closer together, smaller text with a mouse.
- **The morning brief is easier to read**: one line per item with a small dot, its extra lines
  open in place, and the Tweak tip no longer sits inside it.
- **The README shows your page properly**: sharper pictures, a short animation of the page,
  and what you tap on it rather than what to type in a chat.

### Fixed

- **An update brings your page up to date by itself.** Saying "update", in any words, or the
  daily check taking one, refreshes the page at once with no question; it was decided before
  the update arrived, so a chat stopped to ask. The offer to pin the page is made once ever,
  and a timer or background job that brings nothing is never mentioned.
- **A note over its limit is refused, not shown as "287 of 280".** A follow-up was measured as
  a first note; now each is held to its own limit and never cut for you.
- **Every way of saying you moved is caught** when your profile says never to ("just moved",
  "moved from", "relocated"), not only the exact phrases listed.
- **A follow-up follows up your last message.** A draft answered someone's year-old offer and
  repeated news your unanswered August message already gave; drafts now read the whole
  thread and refer back to your latest message.

- **Your page stopped updating once the job list grew past one record's size**; a big section
  now goes in parts and arrives whole.
- **One application, one folder.** Checks and notes for the same application went into two
  folders, one with the employer's name twice. Profile upgrade: one-folder-each moves them
  together, keeping both copies where they differ.
- **An employer's revenue was read as the pay** ("annual revenue in the hundreds of millions
  USD") and asked about as pay for another country, while the posting's own C$ figure was
  missed. Money about the company is never pay now.
- Detail views (an interview's prep, a conversation) showed as a bare browser box.
- An application only drafted showed under Applied with "I heard back".
- A connection request nobody accepted offered "Draft the follow-up".
- A contact whose first note was already written showed no way to it.
- The same follow-up read "due yesterday" in one place and "2 days late" in another.
- Settings' icon looked like a sun; buttons all but vanished in the dark look.
- Your page is always one tap away from a chat: ask for it in any words and it opens.
- "To Juno at" with nothing after it when no employer is on file.
- An interview's line read "Next: ... ()" and "[object Object]" for its format.
- A contact's next step showed the app's own wording and a command ("state.py set ...").
- "No more roles from this employer" saved the employer under a name the bar never matched.

## [4.0.0] - 2026-10-26

### Added

- **Everything happens on one page now.** Your search has its own private page, on your
  phone and your computer: what needs you, your jobs, your drafts, your contacts and a chat
  with Claude, in light or dark to match your device. Claude works in the background and
  shows its progress there, and nothing is ever sent for you. Your chat gives you the link
  after this update; pin it and you never need the chat window again.
- **The README and the start guide show your page**, with a short demo and screenshots. Every
  name in them is made up.
- **One chat answers your page, so a tap never wakes them all.** The chat that set you up
  looks after the page until setup is done, then hands it to a small helper chat of its own
  ("Job search: Claude's helper (keep this)"). Every other chat leaves the page alone and
  says nothing about it. If nobody answers, the page says so and one link starts a chat that
  takes over.
- **Your brief lives on your page.** Before it counts anything it takes in what you ticked
  there, it links your page rather than a file, its questions wait on your page, and the
  page is up to date after each one.
- **Move your brief or take a break, from your page.** Change its days and time, or pause
  your search until a date: the brief rests and nothing is chased meanwhile, and on the day
  you come back one brief says what is waiting.
- **Your page is easy to find again**: Claude offers once to pin it to the side of Claude,
  and every brief links it.
- **Each piece of work Claude hands to a chat of its own runs on the model that work needs**:
  searches and research on a cheaper one, anything an employer or a contact reads on the
  strongest, never a cheaper one.
- **Setting up happens on the page too**: say "set me up" once, then answer one short
  question at a time, with your private copy made in one click. A setup left half-way, or
  a copy several versions old, carries on from where it was.
- **Anything Claude made can be changed with one tap**: Tweak on a resume, letter,
  message, job list, prep or brief offers the changes that make sense for it, says what
  each costs before you press Apply, keeps the old version, and learns what you prefer.
- **Problems and good ideas show on the card they belong to**: a closed link, a deadline
  tomorrow, a referral to ask first, or a similar skill you hold ("Asked for Tableau, you
  have Power BI"). Never a pop-up, and at most one suggestion a card.
- **Setup is quicker and cheaper: the app now knows the job market you start in.** For 20
  countries, 18 fields, every career level, the biggest states and provinces and remote work,
  it carries the job boards (with what each one's rules allow, checked by code), the wording
  postings use for a work permit or citizenship, how a resume is written there, where pay is
  published and how the big cities are named, each with the page it came from and the day it
  was read. Setup reads that first and researches only what is missing, such as your own town
  and your target employers. A profile already set up is not redone.
- **No resume? Build one with Claude.** Say "build one with me" and a short interview, one
  job at a time and small enough for a phone, writes your history, starting from your
  LinkedIn download where there is one. You leave setup with a one-page resume, and nothing
  in it is a result you did not give.
- **A design for your documents per kind of employer**: the fonts, sizes, margins and
  alignment. Classic for banks, insurers, law, consulting and the public sector; modern for
  technology companies and startups. A new search gets them; an existing one looks exactly
  as it did until you ask. Every design is checked to read cleanly in an applicant
  tracking system before you see it.
- **"Show me around"**: a short tour of what you can ask for, offered once at the end of
  setup and whenever you ask.
- **Jobs a search set aside can be brought back.** Ask to see what was filtered out and
  why, and name the one you want: it joins your shortlist with the reason kept.
  Each round also writes `filtered/<round>.json` beside its summary, in `--summary-dir`
  too, so that folder now holds a `filtered` folder as well as `<round>.json`.
- **Apply links you can trust**: tracking is taken off every link, and where the employer
  publishes its own listing, the link is checked against it and points there.
- **A chat on your own computer works on Windows, Mac and Linux**, set up with no password
  and nothing installed first. A Mac gets a current Python of its own, and Apple's is left
  alone.
  The batch check is now `tools/verify_batch.py`, reading PDFs with pypdf, with the same
  checks, flags and exit codes; `tools/verify_batch.sh` only starts it, so a test that
  reads the checks' source reads the `.py`, and the Skills block is read up to whichever
  heading follows it.
- **A resume and its cover letter can take a colour chosen for a kind of employer** (a bank
  in navy, a startup in teal) **or for one application.** Nothing changes unless you ask:
  every document stays black, and a colour never moves a word, a line or the page. Ask
  Claude for a colour and it writes the setting for you.

### Changed

- **What a person's own tests may see change in 4.0** (each deliberate):
  `tools/verify_batch.sh` hands over to `tools/verify_batch.py`, which now runs every check
  (`check_numbers`, `voice_check`, `--soft-ok`), so a test that reads the script's text reads
  the Python file instead; the example cover letter dates itself with a placeholder, never
  `\today`, because each letter keeps the date it was made; a round's folder holds a
  `filtered/` folder beside its file; and `stage_picks.py assemble` needs both audits for a
  pick, naming one with no code audit as missing rather than stopping the batch.
- **Every change to your page's own design reaches an open page**, a small wording fix too.
- **The page's privacy line says what is true**: only you can open it unless you share it,
  and it holds first names, employers, your drafts and your setup answers, so keep it
  unshared.
- **No question about using Claude on a computer recommends it**, and nobody set up before
  that question is asked it now.
- **More names your own checks might use were retired**: `place.RECOMMEND` ("If you have one you can use, say yes") and `brief.page_parts` (with `brief.py --json`), and the command `tools/setup_state.py` with its names (`setup_state.EXIT`, `PAGE`, `READY`, `ROOT`, `SAY`, `STATES`, `main`, `paste`, `state`, `this_copy`). No chat on a computer is recommended any more, the page builds its own brief, and `python3 tools/app.py start` is the one way any chat finds out where setup stands (`--paste` prints the line for a new computer).
- **Four messages your own checks might have named were retired**: `env_check.BREW`,
  `place.SHORT_SIGN_IN`, `place.SHORT_TWO_CHATS` and `place.SIGN_IN_ONCE`. The reading step
  now asks for the LinkedIn sign-in itself, once, when it finds you signed out; the set-up
  of a computer needs no Homebrew; and no chat on the computer is recommended for everything.
- **Every chat starts lighter and starts the same way.** Claude's standing instructions are under
  a fifth of their old length, so every message in every chat costs less: they now hold only
  what every chat needs (one command to start, your page first for everything you see,
  plain words, saving), and each other rule is read only when the work that needs it runs.
  Nothing was dropped: a check proves each rule still has a home.
- **Setup is shorter**: two short messages and four questions. The research runs in the
  background, your first shortlist arrives as the proof it works, and your brief is set up
  at the end without a question.
- **A search already set up is never set up again.** A chat that finds it, even while
  another chat is still saving it, carries on from it and never asks for your resume.
- **A chat on your computer signs you in to LinkedIn when it needs to**, says once that
  signed in shows more of each person, and asks for your LinkedIn download by itself, with
  no warnings in the way.
- **Fewer first-time lines**: two a day at most, and a tip seen in one chat is not repeated
  in another.
- **No email, and no other connections**: the app never reads your inbox.
- **The date of an application is the day you applied**, written when you tell the app,
  never a guess from when its documents were made.
  A redrafted row keeps its `date`, part of the key two chats' trackers merge on, and the
  tracker gains `applied_on`, `confirmed_by` and `confirmed_at` at the end
  (`record_drafts.HEADER`), blank on rows from before them.
- **Updates still arrive by themselves.** If you would rather choose when, say so ("only
  update when I say") and the app tells you once when one is waiting.
- **Setup and checking cost less of your Claude usage**: setup researches with one helper
  instead of five, and the helpers that research employers and check every document start
  without the app's long instructions, which they never needed.
- **Your brief costs far less to run**: code gathers it with one command and a small search
  helper finds the news, so a run uses about a third of what it did, and nothing it promised
  is dropped. The news now comes from search results, never pages opened.
- **Follow-ups start from a draft the app made and checked**, so Claude only finishes what
  code could not.
- **Taking an update is quicker**: the app's own tests are not run again on your computer
  for an update its test machines already passed on Linux, a Mac and Windows. Your own
  checks still run every time.
- **A scheduled task runs at most once a day**: each run costs a whole chat's worth of
  usage, so nothing is ever set to check every hour.

### Fixed

- **Two chats on one Windows computer can save your contacts at the same time**: one used
  to fail with "It could not be done" while the other had the file open.
- **Your page is quicker to bring up to date with a big contact book**: the same dates,
  names and message words are read once a build, not thousands of times.
- **Composing a note leaves nothing behind.** The parts a first note was built from wait on
  this computer until its draft is written, never among your files, where every note composed
  and not sent left a file that stopped the next update.
- **On Windows, a save no longer shows as unsaved work.** Every file the app writes has plain
  line ends there too, so a settings file saved with nothing new in it is no longer a change,
  two chats answering the page at once wait for each other, and GitHub's command is found
  the way Windows finds it.
- **Job postings read from employers' own hiring systems are cleaner** (openroles 0.4.0):
  text a posting hides from its readers is left out, Lever, Ashby and Gem postings are read
  from their full descriptions, and words beside bold or linked text no longer get a stray
  space. Checking a job site's rules for automated readers takes milliseconds where one
  large file took minutes, which had stopped setup on that site.
- **A job site's requested gap between requests is kept exactly on Windows.** Python 3.12
  and older read the steady clock there in 15.6 ms steps, so a gap could fall a step short.
- **On Windows, a user folder whose name has an accent no longer trips anything up**: a
  Python installed there is found and its path read right, by the set-up and by the app, and
  a Python settings file holding an unusual character no longer stops every command; a
  PDF's pages are counted there too.
- **Looking at your contact book or messages no longer creates them**: a missing file stays
  missing until the first save writes it, so a check for updates leaves no new files behind
  (`state.load_contacts`, `state.load_threads`).
- **Two names your own checks may use are back**: `holidays.is_holiday`, now counting a
  holiday kept in the next year's table as the business-day count does, and
  `score_eval.EXPECTATIONS`, the hard cuts of whatever screened-postings corpus there is.
- **A name your own checks use is never removed without saying so**: every change to the
  app is now checked against the names the last update gave you, and one taken away on
  purpose has to be listed first, with the date, the reason and a line here that tells
  you (`tools/public_names.py`).
- **A kind of tool named in two places is one family now.** When your field's starter list and
  the app both name, say, a CRM, a tool from either one counts as a near match for the other,
  and a tool both name is weighed once, not twice.
- **A copy set up as the app's example person** no longer reports that person's name in
  the app as a leak; the example is the app's own.
- **A new computer could not save anything** when its git had no name set. Your copy now
  takes your GitHub name and GitHub's private address for it, for that copy alone.
- **Job titles are clean**: badges such as "Easy Apply" and a second copy of the place are
  taken off, and nothing that is part of the title is.
- **Years of experience and degree requirements** are read in more of the ways postings
  write them, and "18 years or older" is never read as experience.
- **Taking an update could put you back on an older version** the second time; it no
  longer can.
- **On Windows, a job search stopped on its last line** when your job search folder and the
  computer's temporary folder were on different drives.
- **Text in any alphabet is read and written correctly on Windows**, in every file the app
  opens.
- **Text a job page hides from readers is removed** before anything reads the posting.
- **A job naming a language only as a market** ("Spanish-speaking markets") is no longer
  thrown out, and the jobs thrown out that way come back.
- **Where a search finds several roles at one employer**, it keeps the one that fits you
  best.
- **A job past its closing date** no longer comes back, and a job you bring back stays back,
  even when it is a relisted copy.
- **Searches stop asking for more pages once a page is empty**, so fewer requests go to job
  sites, and a slow search keeps every description it fetched instead of losing them all.
- Smaller search fixes: tracking in a link no longer makes one job look like several, a job
  on a similar-named board is no longer called closed, a redirect to a site you switched off
  is not followed, and finding an employer's job board works before setup is finished.
- **A tracker or contact book saved from a spreadsheet** merges between chats with nothing
  lost, keeps its accented names, and no longer stops the check for updates.
- **Two chats working at once no longer clash over any of your files.** Your setup
  answers, page, settings, Tweak buttons and tweaks, the employers you judged or ruled out,
  your contacts' readings and notes, your research, your round shortlists and the app's own
  records now merge piece by piece, with nothing either chat added lost; where both changed
  one answer, the one given later is kept and you are told what the other said.
- **A reply that mentions leave but answers you** counts as a reply, and a late reply to a
  conversation that had gone quiet shows as owed.
- **A referral in progress keeps holding cold applications** at that employer while the
  person referring you writes.
- **Messages from a LinkedIn download are dated on your own clock.**
- **Referral asks go only to people who have replied**, and no longer end "if not?".
  `compose.referral_ask()` takes `thread=`, their contact_id or their message rows, and
  raises without it or when nothing in it is theirs.
- Smaller networking fixes: saving works in folders with brackets in their names,
  unaccepted connection requests no longer show as overdue, columns you added by hand
  survive saves, an interrupted save no longer cuts a file short, interviews booked with a
  time reach the due list, and the networking view is faster on large contact books.
- **Every value that reaches a resume or letter prints as written**: an email with an
  underscore, a LinkedIn link with % in it, or an "&" in a heading no longer breaks the
  document or drops a line. Drafts not yet sent are made again.
- **Neither check on a draft can be skipped**: a draft goes out only after both have passed,
  for that exact draft.
  `stage_picks.py assemble` holds back an `audit_<slug>.json` that is a bare draft, or
  that lacks the code and model audits of that draft; only a record `stage_picks.py
  audit` wrote after both is assembled.
- **A resume that compiled with an error is never called a clean fit**, two-page resumes and
  letter-size paper pass the design check, and every contact line the resume prints is
  checked.
- **An employer named in another alphabet gets a file name of its own**, and the words of a
  posting reach Claude only inside a fence.
- Smaller document fixes: small numbers and year-shaped numbers are checked like any other,
  Canadian spelling is checked for more words, the summary has one length (36 to 52 words)
  everywhere, and a requisition number is taken off a role the same way wherever it is named.
  The example letter (`cover_letters/cover_example.tex`) has the four blocks the renderer
  writes, and a written-out date placeholder where it had `\today`.
- **A refused update keeps your unsaved file**, the daily check follows your own day, and a
  rewritten copy of your search offers a command that carries only your own work.
- **On Windows**: Git installs under a user folder with a space in its name, accents
  survive, Python and time zones work, and scripts run in Git Bash rather than a missing
  Linux; a second chat open at the same time is the only one told to take its own folder;
  starting over works in the Mac's own shell.
- The safety check refuses every setting that would run a command without asking.
- **On Windows, two chats changing one row** now merge by which change came later, as
  everywhere else, instead of leaving the row for you to settle.
- Designs compile from a copy kept under a folder with a space in its name.
- **The brief is twice as quick** on a large search: a call prep finds its application from
  one look at the tracker, an employer's name is worked out once, a contact's follow-up looks
  at the applications and postings once a run rather than once a contact, and finding an
  application's folder no longer loads the tools that write documents.

## [3.13.0] - 2026-10-24

### Added

- **Every resume's text is black.** The name, the section titles, the rule under the name,
  the contact line, the links and the bullet marks were blue or grey. Nothing else moves:
  on real resumes every word sits where it did, on the same pages, in the same fonts. A
  resume drafted before keeps its colours until it is made again.
- **A message that needs no answer can be marked so.** A "thanks, will do" or a "good luck"
  no longer sits on the list as a reply you owe: `state.py no-reply <contact> --why "<what
  it was>"` says nothing is owed, and can name a day to look again.
- **A file can go on a message already logged.** `state.py attach <contact> <file>` puts it
  on the newest message you sent them, so a resume sent after the message was logged is one
  record, not two.
- **How many people you write to at one employer is yours.** `PEOPLE_PER_EMPLOYER` in
  profile/networking.py (two, as before, when unset), and one employer where you want more
  is yours to name for that employer alone (`reading.py more-at "<Employer>"`).
- **An InMail is written only for someone who will get it.** Whether a message to someone
  you are not connected to is free or spends a credit shows only in their message window:
  the reading step can open it, type nothing, note which it says and close it, and a draft
  waits for that answer. The labels it looks for were seen on LinkedIn's screen and are not
  yet on its help pages.
- **Saving your work runs the same in any shell.** `python3 tools/save_state.py` stages the
  files that are yours, a file of yours that was taken away (a sent draft) as gone, and never
  the build files; the loop it replaces stopped with "no matches found" in the Mac's own
  shell before it had saved anything.

### Fixed

- **A second chat answering someone already answered is caught.** Logging a second message
  to someone on a day one has already gone, with nothing from them in between, is refused
  and shows the one already logged, unless a resume goes with it or it says `--also`. A
  call, an accepted request or the note on a request is not a message here.
- **Two chats saving what you taught the app at once no longer clash.** Your rules, the
  examples you approved and the employers where you asked for more people now merge entry
  by entry, as the tracker and the contact book already did.
- **A follow-up date worked out from an older copy of your messages no longer replaces a
  live next step.** Where one chat wrote what happens next with someone and another worked
  out a reminder from an older copy, the step that was written is kept, and the reminder
  comes off anyone who has written to you since.
- **"Happy to connect" is no longer read as an offer to introduce you.** It is the reply to
  a connection request, and the advice was to send your resume unasked. Being offered a
  chat or a coffee is read as its own thing now (a new reading, `chat_offered`): say
  yes and propose two times. "Not available to chat" is still read as a no.
- **Someone whose headline writes their employer's name short is no longer read as having
  left it** ("at <Name>" for "<Name> Asset Management", "<Name> Bank" for "<Name> Bank of
  <place>"), and a "500+" on its own line on a card is never taken for where somebody
  works.
- **Your own wording is never a finding.** Your opener, your close and the messages you
  approved as examples were failed as stock phrases whenever the wording check ran on its
  own. A letter is still held to the house style.
- **The tip for a first round of notes is not shown once you have sent some.**
- **A degree with another way in is read as optional, whatever words offer it** ("or
  through substantial technical work, research, or projects", "in lieu of a degree") in the
  degree's own sentence, and a years bar is no longer dropped because something else in its
  sentence was a plus.
- **On a Mac, a resume's text no longer runs your name and city together as one word.** A
  current TeX install, a Mac's included, draws the name in a way the template's spacing
  never reached, and a text extractor read the name and the city as one word. The name is
  drawn a little higher there, and nothing else on the page moves; resumes made in the
  cloud are unchanged.
- **The resume checks read the same on a Mac.** They printed sed errors there, and flagged
  every bullet as a repeat on resumes whose text puts each bullet mark on a line of its own.

- **Steps for another site's screens no longer carry a note meant for Claude.** Once the
  steps for a screen were two months old, a line for Claude asking it to re-check them, with
  a file path in it, sat among the steps you are given: in the fix for job sites a cloud chat
  cannot reach, and in the steps after you say yes to one of the app's questions. Claude
  still gets that line, apart from your steps. It would first have happened in December.
- **The maintainer's leak check no longer fails on a word the app already used.** Every
  employer in the tracker goes on the list of names the public app must never carry, and
  one whose name is an ordinary word in the app's own text failed every check until it was
  added to a list by hand, one employer at a time. A name the app used before the tracker
  recorded it is now set aside by itself, and the check says which; a name that reached
  the app only afterwards still fails it. The daily look at the public app does the same.

## [3.12.0] - 2026-10-23

### Added

- **Nobody you have already written to is suggested again, on any channel.** Every list of
  people to write to now goes through one check: your connections at an employer, a search,
  a pasted people search, a page read in your browser, the queue of first notes, and any
  list a chat puts together itself (`tools/network/surface.py`). It finds them in your
  contact book by their LinkedIn address in any of its forms, or by their name at the
  employer your book or your connections file has, reads the whole conversation on every
  channel, applies your employer bar and any hold, and says why anyone is left out. Before,
  each step made its own check, and people already written to on another channel, and at
  employers your bar rules out, got through. An employer nobody has judged against your bar
  is judged once before its people are shown.
- **Old connections are read before anyone writes to them.** Your connections file has no
  location, and its employer and title may be out of date; someone known only from a
  connection made more than six months ago is shown with that warning, and a note to them
  written from their card alone is refused until their profile is read.
- **Your own follow-up rule.** `FOLLOW_UP_DAYS` and `MAX_UNANSWERED` in
  profile/networking.py: the days of silence before a follow-up (calendar days, weekends
  included), counted from your last message or the day they accepted, and how many messages
  in a row may go unanswered.
  Unset, nothing changes: six business days and one nudge. Where you have already said your
  rule in a chat, it is written into the setting for you. Each contact waiting on a reply
  gets the date on their row, so the brief brings it back on the day, and the row says which
  rule set it; at the limit it says so and keeps the day to close the conversation. A date
  you set or words you wrote on a row are never changed. A setting that is not a number is
  ignored rather than stopping the tools. Profile upgrade: follow-up-dates.
- **A new LinkedIn download every fortnight.** The brief asks for one once the last is 14
  days old (`EXPORT_EVERY_DAYS` in profile/networking.py to change it, 0 never asks), with
  LinkedIn's steps checked that day. Taking it says first what changed since the last one:
  new connections, requests accepted, replies, and requests still waiting.
- **Applications are delivered one way.** For each role, one file card holding its resume
  and cover letter, captioned with the role, employer, pay, location and apply link; then
  one table of role and apply link. Never a link to a file in the repo, which does not open
  from the desktop app; the path is written underneath as plain text.

### Changed

- **The due list and the LinkedIn import are quicker, with the same answers.** The due list
  read every logged message once per contact: on about 1,400 contacts and 8,600 messages it
  took 3.3 seconds here (5 to 5.5 on a laptop) and now takes 1. Importing a download of
  2,400 messages took 14 seconds and now takes 1.
- **One LinkedIn address in any form is one person**, including the phone site's addresses
  and an accented letter written either way.

### Fixed

- **Years of LinkedIn history no longer fill the due list.** The day a person's whole history
  came in, their due list went from 24 overdue to 655: every old conversation where the
  other person wrote last read as a reply owed, and a resume asked for in 2021 came first,
  1,801 days late. Anything owed more than 45 days with nothing done is now counted in one
  line instead of listed (the conversations view still shows each one, and a date you put
  on one brings it back), and requests nobody accepted are one list to withdraw, not people
  to write to. Recording them withdrawn all at once records only that list, never one you
  put on hold.
- **"Bachelor's or master's degree" is read as a bachelor's.** Preparing an application read
  it as a master's, required, with no way round it, whenever it was written with a curly
  apostrophe or not; the score already knew better, and now the screen and the posting's
  summary agree with it. So are "a master's in statistics, or a bachelor's plus three
  years" and "B.Sc. or M.Sc.", and "a master's or PhD" and "PhD or master's" are read as a
  master's.
- **An application's last check no longer goes round in circles.** A note on a paragraph
  showed it cut short, and the check's answer quoting the whole paragraph never matched it;
  the check now gets the draft it hands back whole, and keeps the company and role it leaves
  out; and an edit made to the checked draft is kept the next time it is checked, not
  written over. A ruling on a sentence no longer settles a longer one edited after it, an
  edit to the outreach note is kept in the note, and a newer correction from the check is
  never undone by an older edit.
- **Facts about an employer that cannot be checked are looked up again.** A new session had
  the facts but not the pages they came from, so each was refused, and the pages were not
  read again because the facts were still recent. Now those pages are read again.
- **Your LinkedIn download is kept, and its messages read in, whenever you give it.** A chat
  read your messages straight from the download to write follow-ups and kept none of them,
  and setup kept only your connections from it, so later chats could not see your other
  conversations. Now the whole download is saved and its messages and invitations go into
  your message log in one step, and on your computer it is kept in your main folder, where a
  chat's own folder cannot take it with it when it finishes. Where only your connections were
  kept, your chat on your computer looks for the download itself, and asks you for it only if
  it cannot find it. Profile upgrade: linkedin-history.
- **The same file sent to someone twice in a day is two messages, not a mistake.** Reading
  your LinkedIn messages in wrote two identical lines for it, and the app's own check then
  called them one message logged twice. The second now says the time it was sent, and lines
  an earlier version wrote that way are told apart the next time your messages are read in.
  Someone LinkedIn lists with only a first name and some dots no longer stops it either, and
  the time is never read as the name of a file sent.
- **An older LinkedIn download never replaces a newer one.** Given one older than the files
  already kept, the app keeps the newer and says so, and a connections file with nobody in
  it is refused rather than saved over yours. A download your computer opened one folder
  deeper than usual is found when the app looks for it.
- **An away message's return date is read from the day it came.** "Back on 5 January",
  pasted on 28 December, was read as the January just gone when the reply advice was given.
- **The due list and a page of people no longer offer anyone the check holds.** A first note
  waiting to go to someone at an employer your bar rules out, or with a hold on them, is
  listed with the reason instead of as due, and a page of people read in your browser no
  longer offers to close someone only because the check held them.
- **Saving your work on your computer no longer trips the desktop app's safety check.** A
  chat ran its steps for saving as one long command, and the app's auto mode refused the whole
  thing as a merge nobody had reviewed, although that step is pre-approved. Each step now runs
  on its own, where the approval applies. If the check still holds one, you are asked to OK
  that one step in a single reply, never to turn the safety checks off.
- **An employer the app names for its products no longer stops every chat's checks** (the
  maintainer's own copy only). Every employer applied to goes on the list of words the
  public app must never carry, and the app's own text names Google, Microsoft, Apple, IBM
  and Oracle for their products. Those five are allowed, whether they came from an
  application or a past job; any other employer is still caught.

## [3.11.0] - 2026-10-22

### Added

- **A short tip now and then, and a word the first time.** The first time you run a search,
  write to people, apply, prepare an interview or a call, or read a brief, the reply ends with
  one line saying the first go may be off and how to tell it what to change. After that, now
  and then, one short tip on getting more out of it (never two days running, each tip once).
  Say "no more tips" and there are none.

### Changed

- **Profile reads no longer wait.** The app sets no reading limit of its own any more: no
  pages an hour or a day, no pause between pages, no break, no slow start after a sign-in
  page, and no note of a page read "early". At one page every two minutes the waiting was
  most of a networking run. Reads go one page after another, as fast as the browser loads
  them, and stop only when LinkedIn itself shows a security check, a sign-out or an
  unusual-activity notice. Any old limit written into your profile is taken out for you.
  Profile upgrade: reading-limits-gone.
- **No cap on connection requests of the app's own.** It held a week to 50 and a day to 25,
  and printed "requests left" as if that were LinkedIn's number. LinkedIn says itself when
  its weekly limit is reached; the app now counts what went and gives no number of its own.
- **More of what reads badly is pointed out before a note is shown.** Telling someone what
  they do ("You recruit for ..."), reading back a detail off their profile, underselling
  yourself ("a long way from my background"), a vague close ("great to hear more"), "swap
  notes", "it looks like", a reason opening "Since you ...", asking a recruiter how they got
  into recruiting, "pretty much", "sometime", "the hardware side" and "hoping to". "It looks
  like" is no longer one of the app's own hedges.
- **Several requests are logged as sent from LinkedIn's sent list, not from memory.** Logging
  a batch at once now asks for the sent list to be read first, which records only what it
  shows; "sent to all of those" once logged 14 where 7 went. Where you named each one as
  sent, that still works.
- **A free message to an Open Profile has a channel of its own** (`--channel open_profile`),
  so it is never counted as an InMail credit spent.
- **Your work authorization goes to recruiters by default, not decision-makers.** A first
  note to a recruiter still says you need no sponsorship; one to a senior reader says it once
  most of the messages you approve for senior readers do (a setting in your profile still
  decides it outright).
- **A profile is read through the page extractor first.** Its output goes to the reading as
  it came back from the browser, quoted, fenced or labelled, with nothing re-typed; the whole
  page text is the fallback. The pace between pages is unchanged.
- **A note nobody would say aloud is not saved.** A sentence with its subject dropped ("Love
  to hear what's coming up", "New to Manchester from Leeds") or nouns stacked where speech
  puts a verb ("pricing models with Airflow underneath") is refused until it is rewritten
  the way you would say it.
- **A never-say phrase written as a sentence opens bans only that.** "Love to hear" now
  refuses the clipped sentence and leaves "I'd love to hear" alone; written in lower case, a
  phrase is banned anywhere as before. Recording one that would refuse your own opener, ask
  or line about you says so at once.
- **Saving and updating are never your job.** Your chats save their work, take the newest
  version and settle any clash between two chats themselves, without asking and without
  explaining how: you hear "Saved." or nothing. They no longer show you git commands, branch
  names, merges or links to their own work, and what an update changed is said in one plain
  line, leaving out the app maintainer's own news. On your computer, saving no longer stops
  for the desktop app's approval each time once you have trusted the folder.
- **What reaches you is plain words, everywhere.** The morning brief ends with a link to the
  brief itself, not to a page about saving it; checks of your own setup, settled clashes
  between two chats, your brief's set-up and the list of improvements waiting are said in
  plain words or not at all, never as a file, an id or a command; and a chat asked to rank
  jobs before any search runs the search itself instead of telling you to.
- **Nothing asks for your email.** The question about reading your LinkedIn job alerts from
  Gmail is gone from setup and from the questions asked each month, and the job round no
  longer reads email: the round itself and your brief are your alerts, inside Claude. A
  `JOB_ALERT_QUERY` line in an older profile is left as it is and read by nothing.
  `/gmail-sync` still runs if you type it; nothing suggests it.
- **A leak in the public app is said in one line** (the maintainer's own repo only): how many
  matches, where, and of what ("64 match(es) in the public app's files, all of them" and the
  one entry), where the sync used to hand the chat 40 file paths to pass on word for word.
  `python3 tools/app_watch.py --all` lists every match; it stopped at 40.
- **No best hour to send, and nothing is held for one.** A request waits until they next
  open LinkedIn, so who is asked and what the note says matter far more than the hour. A
  reader in another time zone is the one exception: their working day, not their night.
- **Setup ends by offering your brief,** the other half of the two chats it recommends, and
  sets it up there and then on a yes; its closing lines name no file or command. The getting
  started guide says the cloud chat's internet setting is needed for searching, not optional.

### Fixed

- **A batch of notes all built the same way is caught, and closes are no longer pushed to one
  sentence.** Twenty notes were saved that were all hello, the same line about you, one line
  about them and "I'd love to hear ...", and nothing said they read as one template. Six or
  more notes in one order are now held back until some are written another way, and notes
  the app writes vary their order by person. A closing question was refused unless it was
  your own ask word for word, which sent every close to the same sentence; any natural ask
  is fine now, and the same close in many notes is what is caught.
- **A note to someone at Visa is no longer refused as talking about a visa.** The employer's
  own name was read as work authorization, so a note to a peer there could not name where
  they work. The word still counts where it is the word ("my visa is sorted").
- **A note greeting someone by their own first name is no longer refused as copied.** When
  their first name was the surname of someone you had approved a note to, the greeting was
  read as that other person's name. Every part of the reader's own name is theirs.
- **After an update, your setup's own checks are kept in line for you.** A chat could say it
  would "flag those for you to update yourself". Nothing about them is ever yours to do or to
  answer any more: they are brought in line in the same go, and at most one plain line says so.
- **A people search narrowed by the right company number keeps it.** Every card said
  "JPMorganChase" and the employer was written "JPMorgan Chase", so the number was thrown
  away as someone else's. A name written with or without its spaces is the same employer.
- **The checks before saving no longer take an update halfway through.** One of the app's own
  checks ran the update command with nothing after it, which in your copy is a real update: it
  merged the newest release mid-run and could put files back to it, so the checks then failed
  on what they had just changed. Found by rehearsing this update on a copy of a real repo.
- **A prep document arrives under whose it is.** Each employer's interview prep and each
  contact's call prep was always its own file, but every one was sent as "interview_prep.md"
  or "prep.md", so two employers' documents looked the same in the chat. What is sent is now
  a copy named for the employer and role, or the person and where they work.
- **An older prep for the round you are preparing is folded in, not counted as told.** Packs
  for the same round under other names ("round_2", "round2_technical") were listed as
  earlier rounds, so their stories counted as already told and nothing in them reached the
  document. They are now offered to fold in, with the notes kept beside an application.
- **A chat that can't reach the job sites says so first, and runs no search.** A cloud chat
  whose settings reach only a few websites searched the web instead and showed jobs that had
  closed months before as leads. Now every chat checks when it starts and tells you the one
  fix before anything else, until it is made, and no search runs in the meantime. Where a
  web search is still used (one board down while the others work), a lead is shown only once
  its own page shows it is still open.
- **Your checks before saving no longer fail on ordinary words.** Outside the maintainer's own
  copy, the check that scanned the app's files for your data is skipped: you never build or
  publish the app, so it could only match your own words, such as a first name one of the
  app's examples shares, and it stopped every save. In the maintainer's copy a job title in
  brackets beside a name is no longer read as a name, and an accented first name is matched
  like the app's own.
- **A stored score is reused whatever shape the seen-jobs file is in.** A copy holding the
  postings without its top-level "seen" key crashed the score lookup `/apply` uses, and the
  round read it as empty, so jobs it had ruled out came back. Both shapes are read the same,
  and the file is saved back in the usual one.
- **A note longer than your plan allows is not saved.** Drafts are held to the same length
  check as everything else: a 307- and a 301-character note had been saved on a 300-character
  plan. One saved before this is caught by the check of the queue before it goes.
- **The sent list logs each note's words itself and says how far back it looked.** Where the
  page folds a note, the draft it came from is logged whole; and a read of the newest ten of
  four hundred says the date it reached back to.
- **A second-degree page with Follow and Message says Connect is under More,** instead of
  warning that LinkedIn may take no request from you, which stays for everyone else.
- **A paragraph about the reader's path is labelled theirs,** even when "I" comes later in
  it, so the batch check no longer calls it a paragraph about you.
- **A people search at an employer uses the company number a profile already showed.**
  `search-url "<employer>"` takes the employer first and builds the narrowed search from a
  number read off any profile's Experience, with no page loaded for it.
- **LinkedIn's page footer is never someone's About,** and a third-degree profile that shows
  no Experience to strangers is read as it is instead of asking for a scroll for ever.
- **Several roles under one employer read as one employer.** A time there written "5 yrs, 6
  mos" or "5 years 6 months", a logo line or the job type before it no longer turned a job
  title into their employer ("has moved on") or into where they work ("role is in").
- **`shortlist --remove a --remove b` removes both.**
- **A recruiter whose card says enough leaves the read list** even when they were put on it
  before their card was read, and is drafted from the card.
- **A batch whose notes mostly open on your own line is caught.** Your opener, ask and line
  about you are yours to repeat, but not as the first sentence of most notes.
- **A contact named like one of the app's examples no longer blocks merges** (the
  maintainer's own repo only). A contact's first name is on the leak list as a
  greeting, to catch a real message copied into an example, and the app's examples greet
  invented people by first name: one contact sharing the name of the app's invented Ana Rook
  failed the leak scan 64 times, on the app's own tests, and no chat could get green. The
  greeting is left out for the first names the app declares as invented
  (`build_app.INVENTED_FIRST_NAMES`); a contact who shares one is still caught by full name,
  profile address, email and contact id, and a test refuses any greeting in the app to a
  first name not declared.
- **Two different messages on one day with one summary are two, not a copy.** A day's
  messages imported from LinkedIn's export carry one summary, and RECONCILE in `state.py`
  read them as one message logged several times. It now compares their words too; a message
  copied twice is still found.

## [3.10.1] - 2026-10-22

### Changed

- **A round is faster than 3.9.0's, and finds and ranks the same postings.** 3.10.0 made the
  search faster but the fetch from a board with a crawl delay slower: each request waited
  the whole delay after the last one ended, which added every request's own time to every
  gap. Now each request to such a board starts a crawl delay after the last one started, in
  the search and in the fetch: still one at a time, never two at once, and never closer
  together than the board asks.
  - Measured offline against 3.9.0: the pinned search from 18.8 to 7.5 seconds, and a whole
    simulated round with a paced board of 95 postings from 61 to 44 seconds, with the same
    postings shortlisted on the same scores.
  - Real boards have not been timed. A board with a crawl delay now gets its requests at the
    pace it asks for, where 3.10.0 sent them further apart than that.

- **The day's first check is quicker, and says the same thing.** A chat checks for updates
  before each piece of work. Every check after the first that day only reads a date, as
  before; the first one no longer does the same work twice. Measured on a copy of one
  person's repo, with the same output word for word: 9 seconds to 3.5 on a day with no
  update, and 40 to 28 on the day one arrives, where most of what is left is your own
  tests, which still run one file after another.
  - The list of what your repo still needs is worked out once, not twice, unless an instant
    change ran or something it reads changed in between, and its probes share one
    interpreter instead of starting sixteen.
  - The maintainer's leak list reads each old copy of the contact book once, and each row
    in it once: 1.4 seconds to 0.7.

- **A wider round sends only the searches the round before did not have answered.** When a
  round misses its target it searches again with more pages, and it used to send every
  request of the first round again from page one: at twice the pages, nine in ten of its
  LinkedIn requests repeated the first round's, and on your own computer, under its cap, it
  sent the same 300 again and searched nothing new. It now carries the first round's
  postings over and sends the rest; a request that failed is asked again. Your own boards
  and the employer boards are read as before.
  - Measured on a simulated round that widens twice: 585 requests to 361, the same postings
    found and ranked in every round. Where one job is listed on two boards with the same
    scores, the copy the first round showed is kept, where it used to be whichever arrived
    first.
- **Profile reads go about twice as fast, with no more pages opened.** The default pace was
  careful's, whose pauses held reads to about 17 an hour, half the cap of 30, so 25 reads
  took about an hour and a half. The default is now fast's pauses, about one page every two
  minutes, which is what the cap was set for: 25 reads in about 45 minutes, simulated. The
  caps are unchanged (30 an hour, 80 a day), and every count is now the same at every pace
  (the spare reads, the paste list, how long a reading stands, the ramp), so the dial sets
  the pauses and nothing else, as it always said. `PROFILE_READ_RISK = "careful"` in
  `profile/networking.py` keeps the old pace.
  - A slow page still doubles the next pause, and no longer stops the day's reads or slows
    the days after: it is far more often your own connection than LinkedIn. A security
    check, a sign-in page out of turn, an unusual-activity notice or a blocked page still
    stops reads at once and starts the ramp.
  - The 5-to-12-minute break an earlier update wrote into your profile, as if you had chosen
    it, is taken out where nobody has changed it since, so the app's pace reaches you. A
    break you set yourself is kept. `git revert` undoes it. Profile upgrade: read-break-freed.
  - No pace is safe: LinkedIn's terms forbid automated access at any pace and it publishes
    no limits. Shorter pauses make a check or a restriction somewhat more likely; stopping
    at the first sign of one is what protects your account, and that is unchanged.
- **LinkedIn's refusal is said at once.** A 999, how LinkedIn refuses a machine, was asked
  six more times over about 25 seconds before the round heard of it. It does not change
  within a round, so it is no longer asked again.
- **`ats_boards.py --probe` reads the employer boards side by side**, as a round does, with
  the same verdicts in the same order. One after another, 92 boards took minutes.

- **Shorter replies and fewer steps, with every check still run.** Where code already runs
  a check, a chat no longer runs it again by hand, and a reply says what failed instead of
  listing everything that passed. The biggest:
  - The document checklist is one line (all passed, or what failed and what needs you),
    not thirty.
  - `/apply` stops once before drafting, with the score, a five-line plan, whether you have
    already applied, and the skills question together, where it stopped twice.
  - A search's reply is one line of counts and the table, plus a line only for what is off;
    after it, one question: which to take forward, and whether you have applied to any.
  - The hand-run steps of a search moved out of the job-scraper skill into
    `manual-round.md` beside it, read only when `run_round.py` cannot run, so a normal search
    loads about 570 fewer lines of instructions.
  - A networking reply shows each note once (the version kept), and each person in a few
    lines; queued drafts come in the same reply as the new ones.
  - An interview pack is sent once at the end of a turn that changed it, and is built
    before asking which stage it is for. `/prep` sends the file with the part to read.
  - `/add-portal` works out the board, its name, its market and a test search itself
    instead of asking.
  - In a person's repo, `./tools/ci_local.sh --quick` is the check before merging.

### Fixed

- **A town whose name starts with a home town's is read again, not passed as home.** "Bury
  St Edmunds" passed as Bury in Greater Manchester, and "Bolton-on-Dearne" as Bolton. A home
  town's name followed by "St", "Saint", "upon" or "under", or joined by "-on-", "-in-" and
  the like, is now flagged for a closer read. A town of its own on your list
  ("Ashton-under-Lyne") still passes, and so does a bare "ON" or "in" after a town
  ("Toronto ON"), or a code between hyphens, since a town's joining word is lower case
  ("Toronto-ON-Canada").
- **A home town's name beside another state of your own country is read again.** "Manhattan,
  KS" passed as Manhattan for somebody in New York. Where your profile names its home region
  as a state or province and does not place the one beside the town, it is flagged. A state
  your profile places is judged as it always was, a home town named like a state is the
  town ("Washington, D.C." for somebody in DC), and a home region that is not a state
  ("England") sees no change. Checked on 458 real locations from one person's rounds: none
  changed.
- **A notice period in a letter says how to ground it.** "I could start within four weeks"
  was flagged as a number the profile does not hold, and read like a figure to take out. The
  finding now also says to write the notice period in `01-candidate-profile.md`; once it is
  there, it is grounded and the flag clears. Only notice wording gets it ("could start
  within", "available to start in", "weeks' notice"), never "within six weeks of joining".
- **A resume sent with no file named comes with the likely file.** RECONCILE said only "name
  it". When nothing was made for that contact, it now names the general resume you had on
  that day (from `documents/cv/`, by when each arrived, a renamed one by when it first
  did), with the command filled in, or the ones you had if more than one arrived together,
  so settling it is a yes. Where the newest you had that day has been deleted since, it
  asks you to name it, never offering an older one.
- **An upgrade another chat has already landed is not listed again as waiting.** After the
  instant upgrades ran, the list was worked out a second time without leaving out what
  another chat had landed on master, so this chat was told to make it again.
- **The maintainer's check of the public app reads every pull request, not only the newest
  fifty.** `tools/app_watch.py --all` read one page of fifty and called it everything, and a
  look after more than fifty had changed moved its mark past the ones it never read. It now
  reads page after page, back to the last one it read before.

## [3.10.0] - 2026-10-22

### Added

- **A resume a contact asked for is one record across chats.** When a networking chat logs
  the ask and a drafting chat makes the resume at the same time, the two now meet:
  - `state.py message|nudge|sent --attached <file>` logs which file went, and
    `state.py attach <id> --date <day> --file <file>` names it on a message already logged.
    A file the drafting chat named but this copy does not have yet is accepted when it
    carries your own resume name.
  - `stage_picks.py stage|single --for-contact <id>` drafts a resume for that contact: their
    name goes in the tracker row's `contact_person`, with "Made for <name>" in its notes, and
    their thread heads `outreach.md` in place of a cold note. With no role named, it names
    your current resume in `documents/cv/` and records it on the contact.
  - RECONCILE in `state.py` names three gaps, each with the one command that settles it: a
    message saying a resume went that names no file, a resume the tracker says was made for
    a contact with nothing in their thread saying it reached them, and an ask the contact's
    row does not record. `open_actions.py` and `--due` say who is owed a resume and which one
    went.
  - Reply guidance for a resume ask or a referral says which resume goes and how to log it
    (`which_resume`, beside the next action).
  - The interview pack says which resume each contact at that employer was sent, and on
    which day, under what they hold.

- **Drafting a batch costs far less, with the same checks.**
  - A drafting pack (`tools/draft_pack.py build`) compiles, once by code, everything every
    drafter used to read for itself: your facts under stable ids, your rules and learned
    rules, the voice corpus and the field contract. It is one cached prefix for the whole
    batch.
  - Each posting is then drafted in one call. It returns the draft with a map of which
    fact each sentence rests on, and code checks it, so the drafter repairs from only what
    fails.
  - Every draft that will be sent gets both audits: code first (`stage_picks.py audit`,
    `tools/draft_audit.py`), then the model auditor, which reads one small packet (about
    3.5k tokens on the example person) in one call and returns its verdict through
    `draft_audit.py verdict`. A draft code alone passed is never rendered. Roles you drop
    are left out with the workflow's `only`, or `stage_picks.py audit --only` and
    `assemble --only` afterwards.
  - What a batch cost, per posting and stage, is kept in `cost.json` (`tools/draft_cost.py`).
  - Measured by size, not yet in a live run: a drafter's fixed reading drops from about 16k
    tokens to about 3k on the example person, and from about 45 tool calls to 3 to 7.
- **`reading.py estimate` says how long the day's profile reads will take** before they start,
  so you choose between speed and tailoring before anything is drafted. `reading.py
  meanwhile` lists the notes to write while a page waits. A recruiter whose card says
  enough is drafted card-only, shown as card-only, with no read.
- **`state.py nudge` and `state.py message` log a later message with its words**, never the
  same words twice on one day. Before, `sent` refused a follow-up and 62 sends in one day
  were added to the message log by hand.
- **A `dm` message kind** for a first message to someone you are already connected to: no
  subject, and LinkedIn's message limit.
- **Drafts are checked together.** The batch check flags one sentence frame with the nouns
  swapped, the same opening or the same close across the batch, and two notes to one
  employer that share a sentence. `reading.py drafts` saves a batch only when it all
  passes.
- **Messages you approved are shown to the drafter first.** `learned.py approve` keeps a
  message whole, with its channel and reader, when you say it is good ("great, both sent",
  "more of this"). `learned.py brief messages` shows the best matches above the rules.
- **One title search feeds every employer it found**, grouped by employer and checked against
  what the search ruled out. It never prints an empty employer.
- **Staging reads each posting by code before anything is drafted.** It reports:
  - permanent or a contract, and when it ends;
  - the stated pay, and whose place it is for;
  - years and degree asked;
  - where and how the job is worked;
  - whether it is a repost;
  - what is already running at that employer.

  A pick with a surprise in it is held, with a plain question, until you answer: a short
  fixed-term contract, pay for another place, an application already in, a referral in
  flight. No model spends anything on it while it waits. Two roles at one employer ask
  which one to draft, unless you say both (`--both`).
- **Your own LinkedIn profile is looked over now and then, for red flags only.** The
  things that would stop people replying, never polish:
  - a city that is not where you are;
  - a current job missing or different from your resume;
  - titles or dates more than a month off;
  - a certificate you do not hold;
  - a profile too thin to trust;
  - a confidential search on show.

  It runs once, then again only when your profile's facts change or outreach is plainly not
  working (a run of unanswered first notes, sized from your own reply rate), and never more
  than once in 30 days. `python3 tools/network/own_profile.py due` costs nothing and says
  nothing when it is not due. It reads your LinkedIn data export, or a paste; LinkedIn is
  never fetched. Profile upgrade: own-profile-review
- **Your LinkedIn export's messages and invitations come into the message log**
  (`python3 tools/network/export.py history --apply`). They are joined to your contact book
  by profile address, or by a careful name match, so the app sees who you wrote to, who
  replied, who is owed a reply and where a resume was attached. Running it twice adds
  nothing, and nothing is sent.
- **Invitations nobody accepted in three weeks are listed, oldest first**, with LinkedIn's
  own steps to withdraw them (the app never withdraws anything). Each one you withdraw is
  recorded so it is never suggested again.
- **A whole round on invented postings is pinned in the tests**, from the job boards to the
  shortlist, so a change that moves which postings a round finds or how they rank fails
  until it is named.
- **`round.log` records each stage's start, end and duration**, and one line for every
  request to a board with a crawl delay, so a slow round says where its time went.
- **Hidden markup, invisible characters and tag characters are taken out of posting
  bodies** before anything reads them. A requirement split by an invisible character is
  now read. (Adapted from an MIT-licensed project's posting guard, credited in the code.)
- **One person in two rows of the contact book is raised, never merged.** A nickname, an
  initial, a reversed name or a one-letter typo is flagged by `state.py` and before
  discovery adds a row.
- **Two weeks of silence after an interview shows on the due list**, asking for a status
  note or the outcome, never a nudge.
- **`/upskill` says which gaps to learn and which to show evidence for**, and counts what
  stopped the postings you skipped.
- **Mock interview feedback quotes your own words.** Each note quotes a run of what you
  said, checked against your answer before it is shown, with a Strong, Solid or Gap band.
  It never gives a score or a hiring verdict (`interview_pack.py feedback`).
- **The pack lists where your resume invites a push**: a short stay, a gap between jobs, or
  a title the role may doubt. Each comes with the likely follow-up and the honest framing.
- **Every pack says it is for before and after an interview, never during one.** Claude
  never records or transcribes an interview.
- **The resume's text layer is checked against its draft** (`verify_pdf.py --roundtrip`, run
  by `verify_batch.sh`). Every line the draft put on the page must be there, in order, and
  any line that is missing or out of order is named.
- **A letter that copies the posting is flagged**: six words or more of it in the resume
  summary or the letter.
- **A keyword report per application** (`verify_pdf.py --keywords`): on the page, held but
  not placed, and not held. It reports only and never adds anything.
- **Tell each employer your own place.** If you tell one employer you are somewhere other
  than your profile says, record it once: `python3 tools/told.py "<Employer>" "<place>"`.
  That employer's interview pack then says what it heard, drops the moved-recently small
  talk, and a message draft to someone there that names your own city gets a warning.
  Every other employer still hears your own place.
- **Change a contact without editing the file.** `python3 tools/network/state.py set
  <contact> --status call_booked --next-action "Call Thursday" --due 2026-10-23 --note "..."`
  changes one row and keeps the file one line a row. A contact book edited by hand, with a
  note that had line breaks in it, broke and had to be restored.
- **"Both are right, leave it."** When the consistency check flags a line that is right on
  purpose, `python3 tools/profile_consistency.py --reviewed <file>:<line>` records that.
  It is not raised again until that sentence changes.
- **An employer the bar does not know is judged once, not failed.** The bar scored a global
  bank, a financial-data firm and a fintech "none" because the person's employer lists were
  written for another sector, and "none" read as failing the bar, so networking would have
  passed them over. The verdict now says "not on your employer lists yet".
  `python3 tools/bar.py unjudged` lists such employers in the newest shortlist.
  `python3 tools/bar.py judge "<employer>" prestige "<why>"` records a judgement once, and
  every later verdict reads it. Your own lists and hard rules still come first. The job
  round and `/network` judge these employers before applying the bar.
- **A rehearsal before each release.** `python3 tools/rehearse_sync.py <a person's repo>`
  takes the update the way a cloud chat and a computer chat would, on copies, then runs the
  day's checks and lands a change. Nothing of the real repo is touched. Its first run found
  the two sync stops fixed below.
- **Light local checks when only your own files changed.** When every change since master
  is yours (contacts, tracker, messages, documents, profile), `./tools/ci_local.sh` runs
  your own tests, reads every state and profile file the way the tools do, and runs the
  guards and the leak scan. It skips the app's own suites, saying so, since they test the
  app, which did not change: about 1.5 minutes instead of 2.5. `--full` runs everything.

### Changed

- **Employer boards are read by openroles 0.3.0** (vendored in `tools/openroles`). One
  posting's odd field or pay never stops a whole board being read, a posting with no readable
  id or title is left out, `posted` and `deadline` are real dates or empty, and a page built
  to stall the reader no longer can. Every Workday posting keeps the id it had, so nothing
  you have recorded against a posting changes.
- **Each widening is 2x, then 3x, the first round's pages**, not a doubling on top of a
  doubling, and a board that asks for a crawl delay is fetched one request at a time. A
  round resumed from a saved scrape with `--expand` says before it widens that the wider
  round scrapes the portals live, since only they have the extra pages.
- **Four deliberate changes can fail a test of your own.** If one fails after this update,
  it is one of these:
  - A reply can now be read as an automatic one, a new scenario called `auto_reply`. It
    drafts nothing (0 sentences), because nothing is sent. A test that lists every reply
    scenario, or asks each for at least one sentence, needs to know about it.
  - Your scoring baseline can move where a posting requires an advanced degree: it now
    costs the points it should. Re-record it with `python3 tools/score_eval.py --update`
    once you agree with the new scores.
  - A pay range under your walk-away floor whose top is at or above your cut line
    (`SALARY_CUT_BELOW`) is ranked with a flag, no longer cut, in the extracted-fields screen
    as in the free one. Only a range below the cut line is cut.
  - A stand-in for `ats_boards.fetch_all` in your tests still works. It is handed `seen`
    and `keep_ruled_out` only when a round is given its own seen file or run with
    `--no-seen-read`.
- **A first note with nothing read is refused** unless it is marked card-only, and a card-only
  note is shown to you as one. 20 notes had been saved and passed with nobody read.
- **A draft obeys the same company limit as the read list**: no third cold note at an
  employer where two are already waiting on a reply.
- **Your own words outrank the house style in every kind of message**, nudges included.
- **The weekly connection budget says it is the app's planning cap, not LinkedIn's**, and
  names the setting that changes it (`CONNECTIONS_PER_WEEK`).
- **What happened is said as it happened**, never as "a LinkedIn warning": "a sign-in page
  on 20 Oct, a near-empty paste today". A page that came back nearly empty no longer slows
  the next day's reading. It still doubles the next pause, and two in an hour still stop
  reading for the day.
- **Where a contact sits is a note, never a skip.** A recruiter, or anyone whose role says
  remote or national, gets no note at all.
- **The profile extractor returns the top card, About, Experience and Education** whatever
  order the page uses, and every read says to scroll to the very end first.
- **A draft no longer needs an outreach body.** One is written by its own small step only
  when wanted.
- **Employer research is much cheaper.** It fetches through one script
  (`company_research.py fetch`), which:
  - reads robots.txt first and keeps the crawl delay;
  - falls back to the site's feed or sitemap when a page is behind a bot check;
  - keeps a note per host, so the next agent and the next round skip a known-dead route;
  - stops at 12 requests per employer per day;
  - never fetches a fresh cached fact again;
  - checks every quote against the page.

  Research saved for a posting in another country is kept apart from the home entity's.
- **A round's search is faster, and it finds and ranks the same postings.**
  - Employer boards are read while the job boards are searched, not after.
  - The health check asks every board at once.
  - A board with a crawl delay fetches its postings in a queue of its own, one at a time,
    its full delay after each one ends, as the search's own sweep of it does, and the fetch
    says how far it has got. No two requests reach it at once, which 3.9.0 allowed. That
    part is slower than 3.9.0: each of that board's postings takes its fetch time longer.
  - Measured offline on the pinned round against 3.9.0: the search went from 18.8 to 10.7
    seconds. A whole simulated round with a paced board of 95 postings went from 64 to 72
    seconds, and the paced board's fetches are the difference. Real boards have not been
    timed.
  - Two orders change: postings tied on every score now always come out in the same order,
    and one posting found under two addresses is one row.
- **A region beside "remote" is judged by whether it takes in your country.** For someone in
  the UK, "Remote - North America" now fails and "Remote - EMEA" passes. A home the region
  table cannot place is still flagged for a look.
- **The screen and the score share one list of degrees** (MBA, advanced, graduate and
  doctoral degrees, M.S.). "U.S.", "Ph.D." or "yrs." no longer ends a sentence. An MBA or a
  graduate degree required now costs the score it should.
- **"(Hybrid)" and "Sr." versions of a posting are the same posting**, for its age and for a
  ruling on it.
- **A posting's sentences are split once, not fifteen times.** Results are unchanged.
- **"What has worked" reports a difference only when it is real**: Fisher's exact test, at
  least 20 in each group, corrected for every comparison made. In simulation the old rule
  called noise "clear" a third to a half of the time; the new one almost never does. A
  route's reply rate now moves a person's score only on that evidence.
- **`/gmail-sync` treats email as untrusted data** and uses read-only tools. It reads a
  rejection before an offer, ignores newsletters and alerts, records a hiring freeze as a
  hold, notes a reply owed, and quotes the sentence behind each change.
- **`/html-report` shows interview rates with their numbers** by channel and sector, and
  says "too few to compare" where they are.
- **The tracker's status words live in one place.** An older "interviewing" spelling reads
  as a live interview everywhere.
- **The pack chooses stories across the whole plan.** No two questions share a story when
  another fits nearly as well. A later round prefers a story not yet told at that employer,
  and a story you mapped is never moved.
- **An answer far over its time, or one that says "we" where they asked what you did, is
  flagged** in the pack's and the call prep's checks.
- **A release rewrites far fewer call preps.** It rebuilds only the preps for live
  conversations: someone who replied, a call booked or a referral in flight. Before, every
  release rewrote all of them: 220 in one repo, twice when two chats synced, though most
  were for conversations long over. A prep whose only change would be its date is left
  alone. Any other prep is rebuilt by `/prep` the day you need it.
- **The state files keep plain line endings** whatever program wrote them. A chat that
  saved the contact book with Windows line endings changed every line in the commit, so
  the diff was unreadable and the row-by-row merge saw every row as changed by both sides.
- **A call prep is written at once, before the employer is researched.** It says at the
  top that the company is not researched yet, and the research and an updated prep follow.
  Before, it stopped and asked for the research first, so a call could come round with no
  prep at all.
- **"Moved recently?" can be answered "per employer"**, for good, by someone who tells
  each employer their own place. Before, it could only be closed by naming one place, and
  a "no" lasted a month. When nothing is known yet, it now leaves a short marker, not the
  whole question.

### Fixed

- **A second language stated as a requirement is cut again when a preference word in the
  same sentence is about something else** ("Fluent Portuguese is required to support our
  priority accounts"), and saved rulings like it are no longer released. A language asked as
  a nice-to-have ("a huge plus", "Desired:", "Bonus:", "an asset", "would be great"), or
  listed under a heading such as "Nice to have:" or "Preferred qualifications:", is ranked,
  your profile's own language included; one under "Requirements:" or "Must have:" still cuts.
- **The credential gate is lifted only by a sentence saying the credential itself is a
  preference or not needed**, never by a welcome, inclusion, accommodation or "priority"
  line.
- **A sentence ending "in the U.S." is no longer joined to the next and cut as a citizenship
  condition**, and rulings saved that way are released.
- **A place abroad is read as abroad.** A remote role in a state or province of another
  country ("Remote, CA", "Remote, California") is flagged for a closer read; an on-site town
  abroad that shares a home town's name ("Manchester, NH") no longer passes as home; and the
  residence cut reads a region named alone ("open to candidates in APAC only") the way the
  location gate reads "Remote - APAC".
- **A heading word inside a sentence no longer splits it** ("Actuarial qualifications are not
  required, but..."), and "Preferred Qualifications" is read as one heading, so a degree
  listed under it is not read as a minimum. Every public screen function takes an empty
  value without crashing.
- **LinkedIn's export knows the app's own resume file names**, so a resume you sent there
  stops being owed, and a resume you logged with its words is not added again without them.
  A resume sent through the portal, or attached to your LinkedIn profile, does not count as
  reaching the contact.
- **"Apply and put me down as your referrer" is one route everywhere.** Staging
  (`--referral-field`), the tracker note and `outreach.md` say it goes in through the portal
  under their name, and RECONCILE no longer asks you to log a message that never goes.
- **A company named as the subject of "is no longer part of" is not an automatic reply about
  a person leaving**, and a CV you logged is shown in your own word and case ("CV sent ... a
  CV attached").
- **Permanent jobs are no longer held as contracts** for "a long-term position", a project's
  typical duration, day rate pricing, a supplier contract until signature, IR35 compliance
  work or "Interim Reporting" in a title; "the duration of the contract is 6 months" and
  "£450 per day" are. Pay written "(London) / (national)" or with a London weighting is read
  as your own band.
- **A draft for one role is never read as another role's at the same employer**, even when
  the earlier pick is no longer staged, and file names never take a requisition code or a
  gender marker ("REQ2026", "m/w/d").
- **The code audit reads concessions only in sentences about you**, so a letter about the
  team's managers is not refused. A call's length, a stretch of time and a date are not
  checked as figures; "over a decade" and "by a factor of three" are. Half an emoji in
  research or a draft no longer stops the batch audit, and a named contact written without
  accents is the same person.
- **`stage_picks.py single --for-contact` with a role but no posting file asks for the
  posting**, rather than saying no role was named.
- **Rebuilding an interview pack keeps every line and section you wrote, where you put it.**
  The tool keeps a record of what it wrote (`.interview_prep.built.json`) and changes only
  its own lines. A rebuild that would lose a line of yours writes nothing and says so, and a
  prep you wrote by hand is never rebuilt over. Live packs are rebuilt again on this update.
- **A place is flagged only where an answer says where you live or moved**, never on a
  sentence about work ("I moved our reporting to dbt") or on the place that employer heard;
  "Where they will push" gets the same check as your answers.
- **A later interview round is prepared with stories that employer has not heard.**
- **What is personal about an interviewer or a contact means their own life**, never a field
  of work, so call preps show the work they post about and leave their life out.
- **Several chats at once:** a chat branch from before plain line endings no longer brings
  CRLF back on merge, and two chats on one computer that both take an update no longer tell
  each other they are out of date.
- **The "when you moved" upgrade can finish**, and the app's own tests pass inside a sync
  rehearsal. The rehearsal starts from a commit only `origin/master` holds and says plainly
  when a commit is not there.
- **The light local checks run the app's checks when an app file is moved into a personal
  folder.**
- **The daily call-prep run's dry run counts only what it would write**, a prep it leaves
  alone is no longer re-rendered every day, and a told place or a changed stock answer
  refreshes live call preps.
- **Mock feedback about a rating model is not refused as a score**, and `--help` works on
  `interview_pack.py` and `prep.py` with no profile.
- **Numbers written as words are checked like digits**, in the resume and the letter:
  "twelve years", "a third of", "halved", "doubled" and "the fifth consecutive year". A
  summary or a letter bullet is checked against your profile alone, so a posting's figures
  can no longer stand in for your work.
- **A sentence citing the posting can no longer carry an employer fact the posting does not
  say**, or lend its figures to a sentence about you.
- **Every research fact a letter cites is checked against the page it was fetched from.** A
  search summary, a quote under six words, or a figure only in the researcher's own wording
  can no longer be cited, and the drafter is told when the research it was given has
  changed.
- **The code audit catches more**: your target sectors are not counted as work you did, and
  it flags an addressee nobody named, softer ways of conceding a gap, leadership or scope no
  cited fact supports, near-identical openings, and a malformed bullet, without stopping the
  batch.
- **Files from another role at the same employer, a stale note, an edited draft or an
  unmarked model audit are never read as this application's**, and recording a
  re-application adds its own tracker row rather than overwriting the one that was sent.
- **A posting's terms are read right both ways**: a stated permanent job is not read as a
  contract, the common contract forms ("Duration: 6 months") are, and pay stated for your
  own area is not queried.
- **A role title made of general words gets a readable file name**, and staging never
  crashes on it; staging names the pack build and the workflow's arguments.
- **Employer research follows robots.txt redirects**, keeps the crawl delay from the very
  first request, shares one daily budget across runs, and never fetches a posting's link
  written another way.
- **The costs of two roles at one employer are kept apart, a symbol a letter's font cannot
  print is caught, and trimming a long letter keeps its closing sentence.**
- **The message log says what happened, in every order it happens in.**
  - A nudge after you answered someone's reply is logged as the one nudge, and logging the
    same chase as a message no longer sets up a second one.
  - `state.py unsend` and `resent` act on the latest message by date, never an older one
    that the export import appended below it.
  - An answer to someone who wrote first is logged as a reply on the message channel,
    whichever command logs it, never as a connection request.
  - Reading the LinkedIn export again adds nothing, even a message with no words, such as a
    resume sent on its own. A request recorded from the Pending page and then found in the
    export is one request, dated the day it went. Invitations someone accepted are never
    offered for withdrawal when one side of the export has no profile address.
  - A line of seven "=" inside a message is words, not a merge conflict. A real conflict is
    still refused.
  - `state.py set "<name>"` refuses a name two contacts share and lists their ids, and
    `nudge` and `message --texts <file>` take the contact ids from the file.
  - After the first message to someone who accepted a request with no note, the next action
    no longer repeats the request's withdraw line.
  - `sent --draft` on a placeholder draft logs it and says how to put the real words on the
    log.
- **Reading slows down after friction, whatever cap you set.**
  - After a security check on a day with no page recorded, reading starts again at the
    ramp's first step.
  - A lower hourly cap of your own no longer switches the ramp off: after friction the lower
    of the two holds. A raised cap still ramps after a hard signal, back up to your own cap.
  - A page that came back nearly empty counts as a page loaded, so the doubled pause after
    it holds.
  - A stop in words the app does not recognise is said in those words, never as a security
    check.
- **A note rests on its own reader.**
  - Approved examples are shown to the drafter without their reader's name and employer, and
    a first note naming the person or employer an example was written for is refused when it
    is for someone else, unless it is the referrer, the referrer's employer or the reader's
    own past employer. A wrong refusal can be lifted for one reader with your reason kept
    (`reading.py draft --own-facts "<why>"`). A waiting note queued before this check is
    listed for a rewrite.
  - Notes below a line of `---` in a queued draft are never read, checked or logged as part
    of the note.
  - The per-employer limit reads the message log, so someone who replied is not counted as
    waiting.
  - A greeting that starts the person's given name (three letters or more) is theirs, unless
    someone else in your contact book answers to it.
  - An out-of-office reply that offers to help is read as a person, and a sentence about a
    team is no longer read as a "no longer with us" message.
  - A recruiter hiring nationally is not cautioned for two cities on their page.
- **The own-profile check no longer flags a promotion listed as two roles at one employer**,
  or a shortened employer name.
- **On a free LinkedIn plan, a request sent with no note no longer uses up the month's
  personalised notes.**
- **`sources.py` answers `--help`, a command missing its argument, or a file typed by
  mistake with its usage**, instead of searching for it as an employer.
- **A second language asked only as a plus, or named as a market, is ranked, not cut.**
  "Bilingual in Spanish is a plus", "Fluency in Mandarin would be an advantage" and
  "experience with Spanish and Portuguese markets" were cut as language requirements. The
  rulings the old reading saved are released on the next round, with nobody asking. A
  language stated as a requirement still cuts, a level written as a test or a grade
  included ("Japanese (JLPT N2) required").
- **Remote places are read the same way by both gates.** A remote role naming a region that
  takes in your country passes whatever country sits beside it ("Remote (US, EMEA)" for a UK
  home); your country written as a code ("US", "U.K.") is home; a time zone is hours, not a
  place to live ("must be based in a US time zone"); and a remote role in a country your
  profile does not list is flagged rather than passed.
- **"U.S. Citizen" written in capitals reaches the eligibility gate**, a data role that
  supports a profession is no longer cut as that profession's credential gate, and Master
  Production Schedule and Master Black Belt are not read as degrees.
- **A ruling on one posting no longer hides a new opening with the same title months
  later**, and a skip recorded for a score no longer blocks.
- **`bar.py judge` keeps every judgement**, even with several running at once, refuses to
  write over a file it cannot read, and a judgement speaks for its own employer only, never
  another with the same first word.
- **A round no longer hangs on Windows over an accented letter**, and a round where nothing
  passes the free gates ends as missed rather than broken. The newest saved round is the
  highest numbered.
- **"I'll pass it on" is a referral, and a bare "I'll pass" is a no.** "Send me your CV and
  I'll pass it on" was read as a decline, which hid the resume ask beside it and counted
  towards the two declines that end a thread. "Thanks, but I'll pass." was read as an offer
  of an introduction, and "I will pass on this one" as nothing at all. "I'll pass", "I'll
  pass on this one" and "I'll pass on the opportunity" are now a no; passing on your CV or
  details is still a referral. A polite "I'm not sure I can help" is a no too, and a no that
  points you on to someone is a referral that never counts towards the two nos.
- **A short paste of a page that loaded is no longer "did not render".** A labelled paste or a
  structured extract is read as the page. A page read before it was scrolled to its end,
  with no Experience on it, is asked for again rather than counted as a failure.
- **"Responsible AI at Scale" in a headline is not an employer called Scale**, so a skip rests
  on where someone really works.
- **"Any data roles open?" is refused to recruiters too**, and a question about whether the
  reader is the right person is refused for everyone, judged by its shape.
- **The warnings fire on the right things.** Your own who-line is not a list of credentials,
  a fact from their own headline is not an inference, and a vague "what your team spends
  its days on" is caught like "how your team works".
- **A second save of an employer's research no longer replaces the first.** Saves now add
  to the file. Two agents researching one employer at once had lost all but one agent's
  facts.
- **A skill you listed is kept on the skills line when the posting names it inside a phrase**
  ("online experimentation" for A/B testing and experiment design).
- **You are not asked about a skill your profile covers under another name**: Azure when you
  hold Azure Data Factory, model deployment when you list model serving. This only removes
  questions; it never adds a skill to a document.
- **A name written with letters after it ("Corwin Haldane, FIRP, GMS") keeps its surname.**
  It was read as the surname "GMS" and matched nobody.
- **The pay band for your own place is read with the one place matcher.** "Wholesale" is no
  longer Sale, and "(UK remote)" is home.
- **The extracted-fields screen cuts pay only below your cut line**, as the free screen
  does. A range under your floor is ranked with a flag.
- **The screen's cut wording is defined once**, so eligibility, internal-only and language
  rulings rest on their own settings. Pay rulings in C$, A$, R$ or kr are read back.
- **Careers-site pages honour a round's own seen file and `--no-seen-read`**, and fit reads
  the round's own tracker.
- **The throttle reads each state file once**, and refuses a contact book with merge
  conflict markers.
- **The location gate reads other countries written in capitals**, every state CSV is read
  through one reader, and `seen_jobs.json` is read as UTF-8.
- **A board's refusal is recorded** when a detail fetch or a job alert is refused.
- **An out-of-office reply is not a reply.** It no longer makes a contact warm or owed an
  answer, and the one nudge waits until two working days after they are back. "No longer
  with the company" says to close the contact and find who holds the role now.
- **A message that greets someone other than its recipient is refused**, and no recorded
  preference lifts that.
- **An invisible character pasted into a message no longer hides a banned phrase**, a
  check-in or a name from the checks.
- **An application's quiet clock starts from the employer's last recorded word**, not the
  application date. The nudge dates are unchanged.
- **`/gmail-sync` looks for late replies to applications closed for silence**, and skips
  an approved change whose row moved since it was shown.
- **Nothing personal read about a person reaches a pack or a call prep**: their age, family,
  health, religion, politics or sexuality. A field of work is not personal: "health insurer"
  stays.
- **A count must count the same thing.** "12 stores" in the profile no longer grounds
  "12 clients".
- **A character the font cannot print, or a font left out of the PDF, stops the render** in
  plain words. Before, the document was produced with the character missing.
- **The guides say one thing each, and say what the code does.** Nineteen places where two
  guides disagreed, or a guide disagreed with the code, now agree with the code:
  - A claim is grounded when one of the profile's grounding sources carries it (by default
    the candidate profile, its summary and the bullet library). The candidate profile wins
    a disagreement, and the disagreement is reported. An older resume, a draft or the chat
    is never a source.
  - A board's robots.txt refusal is overridden only on your yes, while you are there, never
    by a background upgrade.
  - En dashes are banned in the guides as they are in the checks.
  - The networking and application follow-up clocks are told apart.
  - The networking skill says both title searches go first.

  Rules that were written out in several places now live in one, with a pointer from the
  others. A new test keeps every pointer naming a heading that exists.
- **The consistency check stops flagging two things that are not clashes.** A posting rule
  ("a range whose maximum is below 100,000 is a cut") is no longer read as a second
  walk-away floor. "Asked directly, state the expiry plainly" is no longer read as
  volunteering it.
- **An `/upgrade` started on an older copy of your repo stops and says so.** It no longer
  lists the wrong changes or crashes on a change it does not know.
- **The app's own tests no longer go red on your files.** "The example is fully upgraded"
  counted your own tests and your tracker when run in your repo. It now looks only at the
  example person.
- **The hand-over message says what the other chat has done.** It said a change belonged
  to "the chat whose sync brought this update in" even when that chat had only claimed it
  and nothing of its had reached master. It now says which, and how many of its changes
  are on master already.
- **An answer written as a quote is read as the answer again.** After the last update a
  `>` line counted as a note, so a prep that had passed failed six answers with no word of
  what had changed. Where nothing else in the answer is said, the quote is the answer.
- **A placeholder is never "fit to say aloud".** An answer holding `[FILL IN: ...]`,
  `[TODO]` or `<the number>` now fails the check and names it.
- **The prep check reads every section**, not only "Your answers": a question answered
  under another heading is checked, and its draft listed.
- **No compiled Python files under `profile/`.** The tools no longer write them there, and
  the local CI fails with the command that removes any already committed. 128 of them had
  been committed with one person's profile.

- **A prepared answer that says where you live is checked against what that employer
  heard.** A stock answer ("my partner and I came over from London") stated a place the
  employer had not been told. The prep and the interview pack now mark it, and their checks
  fail it, when you told that employer somewhere else.
- **A sync no longer stops on its own place check.** The check wrote a line and left it
  uncommitted, so the next sync, which pulls only into a clean folder, stopped.
- **A sync no longer stops on line endings.** State files already committed with Windows
  line endings read as changed in a fresh copy. They are given plain endings once, in a
  commit of their own that changes no row.
- **`--help` prints how to use five more tools** (the merge driver, `person.py`,
  `personal_paths.py`, `profile_names.py`, `routines.py`). Two of them did their work
  instead.
- **The app's own tests no longer tell other copies they are behind.** A test run wrote the
  day's sync record into the git folder every copy of a repo shares, and `/upgrade` in the
  other copies then stopped with "older than the last update". The record now goes to the
  repo the sync ran in, and the app itself, which takes no updates, keeps none.
- **"What would you do differently now?" no longer takes your answer to "Why now?".** The
  word "now" counted as the topic, so at a bank the question matched the answer you wrote
  for leaving a consultancy, and lost its story. Words for when or where (now, then, today,
  currently, here) no longer count, and "Why now?" is still the leaving question.
- **A rebuild keeps the story each question was given.** A story chosen for a question was
  kept nowhere, so a rebuild without it left "no story yet". The pack now reads it back
  from its own last version, while that story is still in your file.
- **An employer your own list calls professional services is a consulting firm**, even
  with no sector on its row and no research. A consulting firm's pack was offering the
  answer you marked "Not for: consulting".
- **A fact still marked to confirm is never printed as one.** A neighbourhood still waiting
  for your answer was printed as "You live in [CONFIRM: ...]"; the pack now uses your city
  until you answer.
- **Advice in your outcome notes is never "what you were told".** A recommendation or a
  guess from reported processes was listed under "What you were told about this round".
  A line that says who said it still counts, and "The recruiter said round 2 is 45
  minutes" is now read as about round 2, not the screen.
- **A rebuild with no stage named keeps the round's full name.** "Round 2 (technical)"
  became "Round 2", and the stages line held both. A stages line already doubled is put
  right on the next rebuild.
- **The leak scan finds an accented name written without its accents.** A name loses its
  accents on the way into a filename, a slug or a contact id ("Zoë Quillfeather" becomes
  zoe_quillfeather), and the scan matched only the form the denylist held, so it passed.
  Letters with no accent to strip (ø, ł, æ, ß) are spelled out, and a name typed with
  combining accents is the same name. It works one way only: a plain entry does not find an
  accented word, or the app's invented "Renée" would fail the scan of everybody called
  Renee. The app and its history were scanned again this way and are clean.
- **The name guard reads a name with an accented letter in it.** It read capital and small
  letters as ASCII only, so "Zoë Quillfeather" or "Íñigo Ibarrondo" was never a name and
  passed, in a change and in PR text alike. Words the app already holds with accents
  ("Montréal") are known, as plain ones always were.
- **`rehearse_sync.py` rehearses a commit held only by `origin/master`**, as the new master is
  once a PR merges. A clone copies branches alone, so the release candidate was "not a tree"
  in the copy and the rehearsal stopped before it began.

## [3.9.0] - 2026-10-20

### Added

- **A sign-out stop has a way back, on your word.** After a clean sign-in, `python3
  tools/network/reading.py resume --reason "<your words>"` lifts the day's stop, once a day.
  The signal stays in the friction log, marked "person confirmed benign", and still holds
  the ramp back; a second sign-out that day stops it with no resume. A security check, an
  unusual-activity banner or a 999 is never lifted by hand. The stop says the command exists.
  Before, the only way on was editing the ledger by hand.
- **A people page comes with each person's address.** `reading.py extractor --list` is a
  read-only snippet for a people search or an employer's People tab: every card with the
  person's profile address, headline, place, degree and buttons (a mutual connection's link
  on a card is never taken for the person). `reading.py people` takes its output as it is,
  and prints the address of everyone not in your contact book. A page's text has no links,
  and a chat's own script to read them was refused by the desktop app's safety check.
- **A people search from an employer's company number.** `reading.py search-url --company
  "<employer>" --company-id <n>` builds it without a hand-filtered address. It stays
  unconfirmed until `people` reads the first page of results: "7 of 10 at <employer>" keeps
  the number, and "only 2 of 10" says it is someone else's and refuses it.
- **Search for your own function.** `search-url --function` searches your own function
  titles (`TITLE_SETS` "function" in profile/networking.py), each quoted and joined with OR.
- **Interview prep drafts what you ask for.** Ask for an example, an anecdote, metrics, a
  project or a way you might have used a tool, and it writes a plausible one under its question
  with a "Draft: yours to confirm or change" line, never a refusal and never a question about
  whether it happened. `interview_pack.py check` lists every answer still marked until you make
  it true and delete the line. A draft never reaches your profile, a resume, a letter, a form or
  a message until you confirm it. Before, it refused, citing "never write a memory the person
  does not have".
- **One line before a round says what you can read and what holds you.** `reading.py
  shortlist` ends on it, and `reading.py budget` prints it alone: "Reads today: up to N
  profile(s) and M list page(s). What binds: ...", with the exact line in profile/networking.py
  that changes it. Before, you learned which setting held you only from a wait mid-run.
- **The time where they are, at every hand-over.** `reading.py draft`, `queue` and a new
  `reading.py send-time <ids>` print the current time in the recipient's city (from their
  location when it maps to one time zone for certain, else your own `TIMEZONE` or `HOME_CITY`).
  Nothing is held back. In one round, five InMails went out between six and seven in the morning there.
- **Many company numbers kept at once**: `reading.py company-ids "Employer A=1234" "Employer
  B=5678"`, each unconfirmed until a first page of results confirms it. A `search-url` with no
  stored filter now says plainly that a keyword search returns people who do not work there,
  and how to get the number.
- **Your InMail balance, as LinkedIn shows it.** An InMail answered within 90 days gives its
  credit back (LinkedIn's help, read through a web search), and `state.py inmail-credits <n>`
  keeps the balance you see until the month turns. It said "0 of 5 left" while LinkedIn showed
  3.
- **A voice setting**, `VOICE` in profile/networking.py: your shorthand for employers and
  whether you speak in contractions, applied to every note and checked by `advise()`. Absent,
  nothing changes.
- **A "targets" area for what you learn it.** A rule about which employers to pick (`learned.py
  record --area targets`) has its own area, read by `/rank`; it used to go under "messages".

### Changed

- **Profile reads are back to 3.2.5's caps: 30 an hour and 80 a day.** 3.3.0 cut them to 8
  and 15, and with a reading list of at most 5 and a slow first day, a person read about five
  people a day while they could send 25 requests. Now:
  - 30 page loads an hour and 80 a day, of every kind together, at every pace setting;
  - a day reads for the week's requests left (and three spare), not only today's, so one
    sitting can prepare the week, as 3.2.5 did;
  - the slow start (5 an hour, rising each clean day) comes only after LinkedIn has shown a
    signal, never on a first day;
  - reaching a daily cap says the rest are read tomorrow, no longer "or a paste".
  The pauses between pages are unchanged, so in practice an hour reads about 17. No pace is
  safe: LinkedIn's terms forbid automated access at any pace, and more pages raise the risk
  of a restriction on the account. A number you set in profile/networking.py is kept; a
  profile that set `PROFILE_READ_RISK` to normal or fast gets the new caps with its own
  pauses. No profile upgrade: these are defaults.
- **Your caps outrank the presets, and a read stops counting once its note is sent.** A cap
  you set for an hour or a day in profile/networking.py outranks every preset cap of that
  period (list pages, all page loads, the day's list, the slow start after a signal), and
  `reading.py limits` says it was raised to yours. The requests LinkedIn allows a day are not
  a reading cap and are never lifted. Only the profiles read and not yet written to count
  against the requests still to go: 18 read, ten of them already sent to, stopped a run as
  "enough for the 13 left". Notes unanswered for more than 45 days no longer count against
  the two people a company.
- **A round's messages are each built for their reader.** In one round, two InMails went out
  with one subject, one paragraph order and one close. `compose.round_alike()` finds a subject,
  a paragraph order or a close two messages share, and `reading.py batch` (exit 11) and
  `reading.py draft` run it. `inmail()` takes `order=` (who you are first for a senior reader,
  why them first for a peer with common ground, or both together) and `team=`, which closes on
  a real question about their current work; the subject names first a past employer you share
  with them.
- **What a note says about them is hedged by default** ("I imagine you moved ..."), unless
  their own page says it; a fact read off their page, and your closing ask, are no longer
  warned as inferences. A hedge never makes a note too long to send: it goes as written
  instead.
- **New warnings on a draft, each with its fix**: a close that asks nothing about their work
  (an InMail), guessing what they see from their level ("from a Staff role you've probably
  seen ..."), a comparison that never says how ("goes a lot further than"), a word said twice
  close together, a career read back to them as a list ("you did X, then Y, then Z"),
  congratulations followed by a jobs ask, a dump of figures, and more exit lines ("no worries
  at all", "totally fine if not"). Praise from a stranger ("really interested me",
  "fascinating", "impressive", "the kind of work I'd like to do more of") is refused, with
  the plain link between your path and theirs as the fix. "I came across your profile" is
  gone from how a note says it found them.
- **The length you asked for is the length it checks**: `learned.py record --length
  inmail[:reader]=N` sets it, and `advise()`'s own warnings honour `--overrides`.
- **A people page ranks research-only titles (research scientist, ML researcher) below your
  function** when yours is not research, never cuts them, and says once when a first page has
  nobody in your function in your city.
- **A cap you lift is lifted everywhere.** A `PROFILE_READS_PER_HOUR` you set above the
  loads cap now raises it too, and the slow start after a signal no longer holds you below
  your own hourly number unless you set `PROFILE_READ_RAMP` yourself. Any wait for an hourly
  cap names the setting that holds it and where to change it. Before, 1000 an hour written
  to lift every cap was held at 10 for 44 minutes, and the wait said why in no words you
  could act on.
- **A beginner is told what to do in plain words.** When a cloud chat cannot reach job
  sites, it now says so plainly and gives one recommended fix in numbered steps: Network
  access set to Full, which reaches the running chat within about a minute
  (`python3 tools/env_check.py --say`; a round prints the same). Before, it was "blocked from
  this environment", or "add the host under the cloud environment's Allowed domains".
  START_HERE's cloud step and its "On your own computer" section are rewritten as numbered
  steps with one recommendation each: install GitHub Desktop and sign in, clone your copy,
  open it in the desktop app's Code tab with Local. Each was checked against Anthropic's and
  GitHub's pages on 2026-10-20.
- **The place check is said once in a chat**, and again only when what it says changes, or
  weekly while your computer still lacks a tool the work needs. A person who already has a
  chat on their computer is never asked to move. Told weekly, "two chats work best, ask me
  how to move" came back for no reason.

- **A sign-in page the morning after is a session that expired, not friction.** On the first
  page of the day, or 4 or more hours after the last page or sign-in
  (`PROFILE_SESSION_EXPIRY_HOURS`), it asks you to sign in: no stop, no signal. Within that
  window, or a second sign-out the same day, it stops the day as before. The same sign-in
  page seen again while you sign in is one sign-out, never two. A people or invitations page
  that shows the sign-in page is handled the same way.
- **A people page is ranked by how close each title is to your function**: your own titles
  first, then a role in your function, then the rest. A function that is never a route to
  yours (IT support, help desk, operations, warehouse, facilities, office administration) is
  cut with the reason, unless it shares a word with your own function or a request to them
  is already pending.

### Fixed

- **A stop says what was seen and when.** "Signed out mid-run" was written for the first
  page of a day; the stop now reads like "LinkedIn's sign-in page 7 min after the last page
  load (2026-10-20 09:00)".
- **The interview pack's Likely questions are notes, never words to say.** They open saying
  so, quote a stock answer or your profile's wording only while your own answer is unwritten
  (marked "Notes, not words to say"), and once you have written it say only that it is under
  Your answers. A stock answer whose `Not for:` line names this kind of employer is left out
  with the reason, never printed with a warning under it, and one still holding a fill-in
  ("[Customize per company]", "<the employer>", TODO) is left out naming the fill-in.
  Packs already written are rebuilt by themselves, keeping your answers.
- **Notes beside an answer are yours to keep, and never checked.** A line under `Notes:`,
  after `Note:`, or wholly in italics is a note: kept on every rebuild, never read by
  `interview_pack.py check` as part of the answer, so bullet notes no longer fail it as
  "written as bullet points" and an italic note above an answer is no longer taken for its
  opening. An answer that opens on a short framing line ("Two things. First, ... Second,
  I ...") is in the first person when it says "I" by its third sentence.
- **A rebuild keeps your layout.** Blank lines between your paragraphs stay, and where you
  rewrote the "Checking" line in your own formatting, it is not added again above it.
- **A screen asks its standard questions first** ("Tell me about yourself", "Why are you
  looking?", "Why <employer>?"); the questions you added to the map follow them. A later
  stage still leads on what came back from the one before.
- **Hooks are whole sentences**: a research note's first sentence, its bullet marker off,
  cut where a clause ends only when it runs long. A question quoting research is cut the
  same way.
- **"Ask them" asks how a team is set up only after a fact about how it is set up**; after a
  fact about what it does, it asks what the team is spending most of its time on now.
- **The reaction hook no longer fires on what you did not write**: another agent's report or
  a notification relayed into the chat, or a document's own headings ("**Do not say**",
  "## Notes"). "Identical" on its own is no longer a reaction; "these are identical" is.
- **Two rules that apply to the same file or section are not a contradiction.** `CONTRADICTS`
  for two rules on one setting (`networking.py OPENER`) stays; two rules on
  `07-interview-prep.md` or `profile/CLAUDE.md` are two rules.
- **A person read but never put in the contact book is no longer a send lost.** `state.py
  sent` and `reading.py draft` make their row from what was read, or record against the same
  person's row under another id (same LinkedIn address, or the same name at that employer),
  never a second row. In one round, three InMails were unlogged until rows were added by hand.
- **A short list refuses an id that names nobody** (not in the contact book, nothing read about
  them), instead of keeping it until `read` failed on it.
- **A page loaded too soon is kept, never refused.** It was already open and its text taken;
  refused, it had to be loaded again. The breach of your own pace is logged apart from
  LinkedIn's signals, the next pause is longer by the one it skipped, and a page loaded after
  the day was stopped still exits as a stop, so a run reads nothing more today.
- **A request already pending is seen**: "Pending" on a card or a profile marks it as sent,
  and keeps the person off InMail and new-note lists. Two people were nearly sent an InMail
  credit while a request to them was already waiting.
- **A profile with no Connect button says so**, and `draft` warns before writing a connection
  note to them.
- **A never-say phrase is refused in a follow-up, a referral ask, an email and a warm intro
  too**, not only in a first note, and one typed with a curly apostrophe is caught.
- **One check for every message, agreeing with what the composers write** (an audit of the
  networking checks, 2026-10-20). A follow-up, a referral ask, an email and a warm intro now
  run the same check a first note does, not the never-say phrases alone, and an application's
  outreach note is checked the same way, as a message with no length limit. Checks that
  refused or warned on good writing no longer do:
  - a sentence about you ("a talk inspired me to move into pricing") is not flattery, and one
    about how you felt ("your talk stuck with me") is not a guess about them;
  - "who should I speak to about forecasting there?" is not a job ask;
  - "hope you're well" opens a follow-up as well as a first note;
  - a question or an "if you think it would help" offer is not a stacked hedge;
  - the topic word said again in the next sentence is not a repeat, while a word twice in one
    sentence still is;
  - an email after a call is not warned as a first message;
  - a note to someone already connected is checked at its own length, not the 300 of a request.
  A batch check no longer flags your own work-authorization line as two notes alike; a fix
  the checks suggest is never one the next check refuses; each style finding carries its own
  rule name, so `learned.py record --overrides <name>` lifts that one alone; and one input is
  reported once, not three times. Dead functions are gone.
- **Interview and call prep agree with each other** (an audit, 2026-10-20). A call prep
  answers from the interview pack's own answers (your stock answers, why you are looking,
  your work authorization in your words), reads the team research and the posting the pack
  reads, and sends a booked screen with no application to `/interview`. A gap is named by the
  posting's own word ("PySpark", not "big-data engineering is not held"); a skill you said
  yes to is no longer also listed as never to claim; "Why Northwind Co.?" is a motivation
  question; your oldest employer is no longer dropped from the career moves; a declined
  referral is not recorded as a referral; a recruiter is asked about the next stage once. Call
  preps already written are rebuilt, keeping what you wrote. A draft you asked for is shown and
  listed to confirm, never held back as unfit.
- **A contradiction says which entry each command retires.** "Theirs is this one: retire 50;
  the earlier one: retire 51" read as though 50 were the new rule. It now says "If the new rule
  stands: retire 50 (retires the earlier entry 50, <date>)" and the reverse.
- **The docs sync no longer writes one block over another** when a block is empty.

## [3.8.0] - 2026-10-20

### Added

- **Your reasons are asked, never written for you.** Why you are leaving or looking, why each
  move, why this employer, where you are heading: dates and employers cannot say why, and the
  prep used to say "draft one from the profile, facts only". Where no answer of yours covers
  one, the document asks you once, in one plain question, and your answer is kept in
  `profile/07-interview-prep.md` (`interview_pack.py motive`), with the other wordings it
  answers (`Use for:`) and the kinds of employer it fits (`Suits:`, `Not for:`), for every
  later employer. The prep check waits until it is answered.
- **What was read, and what was never logged.** "What they have been told" now starts with
  each person at the employer and every message to them, by date, and flags a message logged
  with no text: check what it said about where you are, notice and pay. `state.py text
  <contact> --date <date> --text-file <file>` adds the words afterwards.
- **"Which team is this for?"** asked first when the employer has more than one posting for
  the role (seen in the search, or said in your notes), and a recruiter screen asks about the
  process: the stages, the next round's format, travel where the work travels.
- **Notes you kept by hand are folded in, on your yes.** A campaign file or a call prep you
  wrote for an employer before its prep document existed is found, and you are asked once
  whether to fold it in, so what was decided in it reaches the next chat. Profile upgrade:
  campaign-notes.

- **A turn cannot end over a reaction nobody recorded.** "Record each reaction" was an
  instruction, and one chat redrafted on nine corrections and recorded none. The app now
  ships one hook (`tools/learned.py hook`, the only entry in the security guard's allowlist,
  never a start-of-session hook): a message of yours that reads as a reaction goes on that
  chat's list, every composer and `reading.py draft` refuse to draft over it, and the turn
  cannot end until it is recorded or skipped with a reason (`learned.py skip`). Claude Code
  may ask you once to allow the project's hook. No profile upgrade: it arrives with the update.
- **What you said is kept as you said it, and shown back.** A recorded reaction prints the
  one-line rule it gives, in your words; lists the earlier rules it contradicts, with both
  dates, so you say which stands (`--replaces <n>`); and can outrank a check by name
  (`--overrides <rule>`), so your voice wins over a default once you have said so.
- **An edit you made before sending teaches the voice by itself.** When a send is logged
  with its words and they differ from the draft, the change is recorded as your preference.
- **The reason for writing is true.** A note can say how you found someone (a search of
  the team, the people page, a referral, a speaker list), a parallel in their own path, or a
  mutual connection you confirmed. A note that says you read, saw or watched something of
  theirs is refused unless you say you did: "I saw your package on GitHub" went to someone
  found through a search of the team.
- **A reading gives reasons that are about the reader.** Their Experience is kept role by
  role, and from it come path parallels, marked inferred ("they moved into <employer> from
  consulting, the move you are hoping to make"). Mutual connections and followers the page
  names are offered to you to confirm, never asserted. A top card whose city differs from
  the current role's own place is a caution.
- **Warnings with a rewrite, before anything is shown** (`compose.advise()`): the phrases
  you rejected ("sits close to", "is the kind of path", "I would value", "high on my list",
  "the route I would most like to follow", "which teams to look at and how to approach
  them", "Data scientist here", a closing question asking how to get hired, a test question
  in place of an honest ask), a list of three credentials, stacked hedges and disclaimers
  ("I can't know from the outside"), an exit in a first message ("if not, no worries"), a
  claim about the reader written as fact, a credential with no reason in its sentence, and
  an InMail longer than its reader needs. Your own words are never warned about.
- **Who reads it decides what it says.** A recruiter, a decision-maker and a peer are told
  different things, each a setting in your networking.py: work authorization and the role
  you want go to a recruiter and a decision-maker by default, never a peer unless one
  message says so; only a recruiter is asked about roles. A decision-maker's ask is the one
  that drew a reply: "Would love to hear if you have anything coming up, or know the right
  person to speak to." No profile upgrade: each has a stated default.
- **A note that points to the right person.** A new shape names the kind of team or work
  and ends on a question the reader can answer by naming someone, which makes a helpful
  reply easy without asking for anything.
- **A phrase bank, so a batch varies without a model call.** The opener and the ask are
  chosen per contact from your own `TEMPLATES`, then your `OPENER` and `ASK`, then the app's
  natural variants (`compose.py phrases` lists them).
- **Read it aloud.** A spoken rewrite is shown beside the draft, and kept only if
  `compose.read_aloud()` finds every fact, name and number kept and nothing added.
- **Your own messages that drew replies come first** (`compose.py examples`): drafts follow
  their shape and wording ahead of any default.
- **Every send keeps its words.** `state.py sent` refuses a send without the words that went
  (a request with no note aside), and an InMail without its subject, which the message log
  now keeps. Messages that drew a reply but were logged without their words are asked for
  once. Profile upgrade: message-texts.
- **A send recorded wrong can be put right.** `state.py resent` corrects the day, words or
  subject of the last message to someone, with the follow-up date moved to match; `state.py
  unsend` takes one that did not go off the log and puts its words back in their draft. A
  batch recorded as drafted asks once whether any went with edits.
- **InMail channel and credits.** A page that shows only Message to someone not connected
  sets their channel to InMail and says how many credits are left; recording an InMail says
  how many remain.
- **A second chat learns at once that an update is taken.** A chat that takes an update's
  upgrades pushes a claim to your repository, after checking nobody else's covers it; of two
  chats that synced the same update a minute apart, the second sees the first's claim before
  anything lands on master. The upgrade plan names what the sync listed and is already in
  place.
- **Your own tests kept in line with each update, by themselves.** The sync records which
  of your own tests an update broke, and an upgrade brings each in line: one that checks
  behaviour the update changed is updated to the change, and one that reads the app's code
  as text is rewritten to run it and check what it does. Nothing is deleted or weakened; a
  test of a part the update removed is still your call. Profile upgrade: own-tests.
- **Your saved intro and ask, rewritten in your voice on your yes.** Where they are still in
  the stiff wording the app used to write ("I am", "I would" at every sentence start), you
  are asked once whether to rewrite them from your messages that got replies. Profile
  upgrade: voice-refresh.
- **Reads react to what LinkedIn shows, not a guess.** One risk dial (`PROFILE_READ_RISK`:
  careful, the old pace; normal; fast) sets every reading limit, each a setting with its
  reason (`reading.py limits` prints them). A check, a sign-out or an error 999 stops the
  day's reads; a page that does not render or loads far slower than yours usually do doubles
  the next pause, and a second within the hour stops the day. A ramp starts a new day slow
  after any friction. List pages (the sent invitations, a people search) have their own caps.
- **One count a computer.** Every worktree and every chat on one computer shares one ledger
  of pages loaded, outside the repo, so two chats on one account no longer each read a full
  day.
- **Reads run off the critical path.** `reading.py next --wait` waits in the background
  until the next page may load, and the chat drafts and shows the notes already read
  meanwhile. A card read (`--mode card`) settles most keep-or-skip decisions without
  scrolling.
- **A people search narrowed to the employer.** Once you have filtered one search by hand,
  `reading.py search-url` builds the next from it; a plain keyword search with the
  employer's name in it is not the employer filter, and found almost nobody who worked there.
- **The day's short list is sized by need**: the requests that can still go today and a
  spare, never above the setting. `reading.py shortlist --remove` takes someone off; people
  since read or closed drop off by themselves.

### Changed

- **Your stock answers are found, and checked against the employer.** A heading that names
  your current employer ("Why are you leaving <employer>?"), holds two wordings, or is
  reached through its `Use for:` line now answers the question, and is flagged CAREFUL when
  its `Not for:` or `Suits:` line, or its own words, work against this employer. One that
  fits is taken before one that does not, and one that would hurt here is listed under what
  not to say even when this stage does not ask its question.
- **The warm route reads what you wrote on the row.** A call booked or a referral in flight,
  stored on the contact, wins over the message log: nothing is owed to the person who booked
  the stage. Whoever put you forward is listed, found through the recruiter's `referred_by`
  too, with the referrer's rule: thanks once, then no update until there is an outcome,
  unless they ask. Before, the prep said to tell them the interview was booked. That is what
  changes in a test of your own that expects "Tell them the interview is booked".
- **A recruiter screen with nobody named is assumed to be with the recruiter** who leads the
  process or booked it, and the document says it assumed so.
- **"Just arrived", or "by <date>", is enough for the small talk about a move.** Where your
  own rule is to say only that you have just arrived, no date or month is printed anywhere.
  Profile upgrade: move-and-area (it writes either, where it had written a CONFIRM marker).
- **Every hiring process folder holds a `job_posting.md`**: the posting's text with
  `process --posting <file>`, else a line saying it is not held yet, which nothing reads as a
  requirement. Without one, the app's folder check failed your own CI. Profile upgrade:
  process-postings (instant).
- **One chat applies an update's upgrades, even when two synced it.** Master is checked
  before a chat is told to start, and again before each upgrade: one another chat already
  landed is merged, never made twice, and the sync says so. The chat whose sync reached master
  first owns the rest; `--take` still hands them over when no other chat is open. RUNBOOK.md,
  "Two chats applied the same profile upgrade", says what to do if it happens anyway.

- **Contractions are fine.** "I'm" and "I'd" may open a sentence again: forcing "I am" and
  "I would" made notes read, in your words, "like someone who just learned English as a
  second language". `CONTRACTIONS` brings the old rule back if you want it. That is what
  changes in a test of your own that expects an opening contraction refused. No profile
  upgrade: "allow" is the default.
- **A late employer is a warning with the reordering, not a refusal**, as the message that
  drew a reply had it, naming its target in the third paragraph (`EMPLOYERS_FIRST`). That
  is what changes in a test of your own that expects `validate()` to report it.
- **A job-ask finding names the phrase and what to write instead**, and no longer spans two
  clauses: "...the work I want to be doing, and I'm looking for my next role" passes.
- **The InMail is a subject and a body, in the shape that drew a reply.** Who you are, with
  the years; one piece of real work with its numbers; why this person, eligibility by
  reader, the open ask; your sign-off. Its subject is who you are by default ("<title>,
  ex-<employers>"), and `compose.inmail()` returns both parts, so the check no longer needs a
  "Subject:" line. That is what changes in a test of your own that expects the old order.
- **The brief note's length for a senior reader is a setting** (`SENIOR_NOTE_CHARS`, 220).
- **The "reaches the recipient" refusal names the word to add.**
- **A merge settles a field both chats changed by which change was later**, and says which
  it kept and what the other side had; only where neither is later does git stop.
- **prep.py --all leaves a document alone when only its date would change**, and counts the
  ones already current: two chats that each rewrote every prep conflicted on all of them.
- **A chat on your computer is told first to take a folder of its own** while it is still
  in your main folder.
- **A slow job board spends its time on the searches that matter most.** Your own boards
  that wait between requests fit only part of their searches into 20 minutes, and which ones
  ran was an accident of list order. Page one of every search at your first place now goes
  first and the places further out last. The round says up front how many will fit, at the
  pace it measured last time, and when a board stops it names the searches it did not send.
- **A buried employer says what to do**, and offers the note reordered where moving
  sentences is enough.
- **A skip prints the exact command that closes the contact**, quoted so it runs as
  printed, to run once you have confirmed nothing else is needed from them.

### Fixed

- **No sentence you never use is put in your mouth.** The prep said `Say "I made the move"`
  where a message disagreed with your profile, a phrase on one person's never-say list. Every
  section the prep writes is now checked against your list; what was said to someone is
  quoted as it was sent.
- **A round's format is quoted only for that round.** The technical round's prep quoted the
  screen's "virtual, 30 minutes".
- **A posting's cut line is not your pay band.** The consistency check read a screening
  rule ("a range topping out between ... is ranked down, not cut") as a band that disagreed
  with your target.

- **What changes on every profile read stays out of your repo.** The stop, the day's list,
  the list-page reads and the sign-in were kept in documents/network; once committed, every
  read left the repo dirty and the sync refused to run, and with it the day's update check.
  They live only in your computer's ledger now, and an older copy's files are moved there.
  Profile upgrade: runtime-files.
- **A read waiting past midnight says a new day began** and what to do, instead of saying
  nothing was left.
- **The sent-invitations list reads each card as its own person, and keeps the note it
  shows.** A note under a sent request was read as the next person's name; it is now that
  request's note, logged with the send.
- **A request is called no longer pending only where the page can show it.** The list loads
  only its newest requests, and every one missing was reported as gone (in one session, 415
  of 425). Anything older is listed as not checked.
- **A name on a card matches the contact however it is written**: a nickname in brackets,
  letters after the name with or without dots, a middle name, an honorific or pronouns.
- **LinkedIn's own cards on a people search are never read as people**, and **a people page
  says who works where**: at the employer, elsewhere (ruled out), or not placed (kept for
  the profile read).
- **Sales, account, business development, go-to-market, partnerships and customer success
  titles are skipped as revenue roles**, unless the role itself is in your function, and the
  skip says what it found.
- **The employer a headline names wins over an organisation badge on the card**, and **the
  whole About is kept for grounding**, shown short.
- **A peer gets the standard note length**, never the senior reader's 220.
- **The voice check skips HTML comments**, so an interview pack's stage line is not read as
  two em dashes.
- **A portal that refuses every request is stopped, and the round says why.** The same
  failure five times running with no success between stops that portal for the round, and
  every progress line names the cause (403 Forbidden, 429 Too Many Requests, timeout).
- **A job board that cannot work this round is found before it is searched, and named
  first.** An answer that will not change within a round (401, 403, 407, 451, LinkedIn's
  999, a board saying THROTTLED, a sandbox redirect, robots.txt, a missing credential) marks
  the board down with what it said, and the check's report reaches round.log as it is
  written.
- **Progress lines stop repeating**: printed when they change, and once more when the portal
  finishes; only portals still sending show minutes left.
- **Your round summaries folder holds only round summaries.** The slow boards' resume point
  moved from `documents/rounds/.sweep.json` to `documents/rounds/.sweep/cursor.json`, so a
  check of yours that reads every `documents/rounds/*.json` stops failing after a round.
  Profile upgrade: sweep-cursor-moved.
- **Two chats on one computer no longer take the resume fonts from each other.**
  `setup_env.sh` never creates, changes or removes anything in your home directory; every
  compile uses that copy's own `texmf/`. No profile upgrade: nothing in your repo changes.
- **A contact's reply you paste in is not taken as your reaction.** The reaction hook reads
  only your own words: not text after "/reply", after "they replied:", in a quote or a code
  block, a reminder the chat adds, a summary of earlier turns or a notification. Curly
  apostrophes from a phone count ("I don’t like this"). "Sounds like a great fit" and
  "awkward timing" are no longer reactions; "that's awkward" and "sounds like a bot" are.
- **A reaction waiting in the chat never fails a test of yours**, and one recorded from
  Python is not put back on the list at the end of the turn. A profile rule adopted by an
  update clears no reaction of yours; a skip is kept through the next record; `learned.py
  retire` takes every number a contradiction names; a rule banning what your profile already
  bans no longer reads as contradicting it.
- **`seen_jobs.json` merges by the later change too.** Its keys are web addresses, which the
  merge split at every slash, so it always stopped for a person. A list both chats added to
  is still left for a person, never settled by one side, and the merge reads git's output as
  UTF-8 whatever the computer's language setting.
- **A send that is refused records no edit**, so the retry does not record it twice. An InMail
  draft logs its own subject line. `unsend` puts an InMail back with its subject and its
  paragraphs, and leaves someone who wrote to you first owed a reply, not "never contacted".
  `open_actions.py` asks for the words with a send it is unsure went.
- **The chat that pushed its claim on an update keeps it** when the other chat's sync lands
  first, instead of both waiting on each other for 20 minutes. The claim push keeps your own
  `core.sshCommand`.
- **Your own tests that cannot run are not run again every time the upgrade check looks**.
- **`compose.py check` and `compose.py read-aloud` run.** Both crashed with a NameError.
- **The app's own asks pass your voice check.** Its default asks for a decision-maker or a
  recruiter said "would love to", which the voice check refuses unless your `OWN_VOICE`
  allows it; where it does not, the composer says it another way, and so does `advise()`'s
  fix for an exit line.
- **A note is checked for the reader it was written for.** `validate()` and `advise()` read
  the reader from the note itself, so a decision-maker's note is no longer refused for the
  work-authorization line a peer's would not carry.
- **The composer's own "I saw your name on <event>'s speaker list" is no longer refused** as a
  claim to have read their work, and a referrer's name after "Hi <name>," keeps its capital.
- **Ordinary sentences are no longer read as asking for the job**: "I want to understand how
  your role changed", "I like to apply statistics", "they are slow hiring", and interest in
  someone's move into a role. "I want a <role>" and "I'd love to apply" still are.
- **Notes that share only your own lines are not called alike.** The batch's "same shape"
  check leaves out your opener, your line about you and your ask, which every note carries
  by your choice.
- **A sentence ends after an acronym** ("at QMX. I imagine..."), so a hedge or a late
  employer in the next sentence is read as its own.
- **Credentials are read from your profile correctly**: the pinned skill by its name (not its
  category, which flagged "bi-weekly"), and certificates from their LaTeX.
- **A Message button with no degree on the page spends no InMail credit.**
- **A stop or a short list is never lost** when this computer's ledger cannot be written: it
  goes to the older file every reader still reads, and `move-runtime` moves nothing it could
  not move. Moving an older copy's list merges it with today's.
- **Settings written as words or strings are read as meant** (`"no"`, `"130"`), and one that
  cannot be read keeps its default rather than breaking every import. A malformed
  `TEMPLATES` no longer breaks drafting.
- **The app's tests never write to a reading ledger you exported** (`LJS_LEDGER`).

## [3.7.0] - 2026-10-19

### Added

- **Interview prep for a process with no application.** A referral that led to a recruiter's
  call, where nobody applied through the portal, could not be prepared at all: /interview
  refused it, and the session wrote everything by hand. One command now registers the
  process (`interview_pack.py process "<Employer>" --contact <who leads it> --role "<role>"
  --stage "Recruiter screen" --date <day>`) and writes its prep document. The process is one
  tracker row marked as a process, never counted as an application, never nudged, never
  credited with a draft, and /outcome, `open_actions.py --due` and the brief all see the
  call. Documents drafted for the role and never sent become that row; an application that
  did go in is refused, because the call is its next stage.
- **One living prep document for each hiring process.** The prep lived in four places: a
  networking prep per contact, an interview pack per stage, hand-kept notes and the chat.
  Now there is one, `interview_prep.md` beside the application, updated in place at every
  stage and sent to you again every time it changes, with a "Last updated" line. What you
  write in it is kept on every rebuild: your answers, what to rework, your notes, and what
  you found out. Per-contact preps at that employer point to it.
- **Answers written to be said.** Every likely question gets an answer in full, spoken,
  first-person sentences, written by Claude from your own profile, and the document is not
  ready until `interview_pack.py check` passes: it refuses resume prose, third person, bullet
  points, pasted profile wording and answers still unwritten. Facts stay in shorthand;
  answers never are. Call preps get the same check (`prep.py "<contact>" --check`), and your
  rewritten answers survive a rebuild. A call prep's "Tell me about yourself" answer now opens
  on a mark saying it is profile wording to rewrite, so a test of your own that expects the
  profile summary as that answer word for word needs the mark in front of it.
- **What they are assessing, and what they want to hear.** The first screen of every pack
  says what this stage is weighing and what a strong answer gives them, and every question
  says what it is really checking ("Why are you leaving?" checks whether you are running
  from something; they want a pull towards the work, nothing against your employer).
- **Prep tailored to who you are meeting.** For each interviewer, named or known only by
  title: what someone in their role listens for and wants to hear at this stage, which of
  your strengths to put first for them, the story to lead with, what their team works on,
  and a question that fits them (a recruiter is asked about the process, never about their
  own posts; a practitioner about how the team does the work the round tests). Only their
  public, professional work is used, never anything personal, and never "I saw on your
  profile". Claude does the research; the document never asks you to.
- **The interview's format.** A recruiter screen, a case, a behavioural or values interview, a
  coding round, a technical deep dive and a presentation each get what they test, their own
  likely questions and drills, read from the stage's name or `--format`, or assumed from the
  employer and the role and said to be assumed. How the process started (a referral, a
  recruiter's approach, an application) changes what to say about it.
- **Small talk that does a job.** The first minutes are prepared from what is true: how this
  stage usually opens and how a true answer walks into your strongest point, what you share
  with the interviewer, the employer's latest verified news as the bridge to "why us", and,
  after a recent move, the honest way through "how are you finding it?". Never a memory you
  do not have. Profile upgrade: move-and-area.
- **What the employer's people have been told.** Every message logged to anyone at the
  employer, and the form, read for where you are, your current employer, work
  authorization, notice and pay, with each line that disagrees with your profile now
  flagged. A referrer told "moving" weeks ago, before the move happened, is the case that
  prompted it.
- **A stock answer that argues against the employer is flagged.** "Depth over a rotating
  client portfolio" said to a consultancy is marked CAREFUL, from `Suits:` and `Not for:`
  lines on your answers or from its own words.
- **More of the questions a screen actually asks**: where you are based, why you are leaving
  (apart from why you are looking), the moves between jobs, notice and start date, whether
  you are interviewing elsewhere, a project in a minute and one with a commercial result,
  leadership from what you have actually done, and, when they apply, how you know the
  referrer, what happens after a temporary permit, and travel at a consulting firm.
- **A chat just for one employer, offered once.** When a stage is booked, you are offered a
  separate chat for that employer: status, stage-by-stage drills scored on a rubric, verified
  news, drafts for the recruiter and referrer (never sent), and a case log, from a prompt
  kept in the app (`automation/prompts/campaign.md`). The rest of the search, the brief
  included, leaves that employer to it.
- **One answer to what a recruiter checks first.** `profile_consistency.py` finds where your
  profile states your pay band, floor, notice period or sponsorship differently from its
  source, or where a stock answer volunteers a permit's expiry against your own rule to
  say it only when asked. You are asked which is right; nothing is picked for you. Profile
  upgrade: profile-consistency.
- **Recruiters hear your own employer-facing work-authorization line**, not the networking
  one. Profile upgrade: work-auth-employer.
- **Networking reads spent where cheap checks cannot decide.** Free sources first, then pages
  that show many people at once (the People tab, your sent invitations), and deep profile
  reads only for the few you will write to that day. The search's own summary now carries
  location and role into the shortlist, unplaced people rank lower and only two go on a
  day's list, and title searches rotate past the ones that found nobody.
- **Requests you send from the LinkedIn app are recorded.** `state.py sent <id>` writes the
  message and clears the draft in one line; reading your sent invitations reconciles the
  rest, and an overdue queued item with nothing logged is marked "unconfirmed" rather than
  "send now".
- **A reversible "dropped" status.** People you set aside before writing to them were closed
  like real dead ends, and discovery then called their employers "already covered".
  `state.py reopen` and `drop` (by id or `--where`) move them back and forth, and discovery
  says how many in the book were never messaged. Profile upgrade: dropped-rows.
- **The pause between bursts of profile reads is yours to set** (`PROFILE_READ_BREAK_MINUTES`
  in your networking settings), with the reasons for every pacing number written down.
  Profile upgrade: read-break.

### Changed

- **A recruiter screen on a live process is /interview, referred or not.** /prep is for
  networking calls; when its contact's call is a stage of a live process it says so and
  points to /interview.
- **/interview and /prep check the model themselves** and say first when interview prep
  wants a stronger one, rather than relying on the morning sync's line being remembered.
- **Call preps are rebuilt when anything they rest on changes**: the contact's status, next
  step or date, a message, the research arriving, a process being registered, or the call
  coming within two days with nothing researched, which they now flag as research to do
  first. The brief rebuilds them every morning.
- **A session starts with `sync_app.py --pull`**, not a bare merge. A master whose history
  was rewritten is never merged into an old checkout: a branch with nothing of its own moves
  to the new master, and one with work of its own stops and names it. Uncommitted changes
  stop it with a list, and a move that git refuses is never reported as done.
- **Employer research has a path for a site that answers 503**: retry once later in the
  session, then the employer's regional, press, investor or job-board pages; a fact known
  only from a search summary is kept labelled "search summary, not read".
- **The permit answer in the interview template follows your disclosure rule** instead of
  telling you to state the expiry plainly.
- **Gentler rounds, and tools found where they are installed, on your own computer**: rounds
  are gentler by default (fewer pages and workers, a cap on requests to each app portal, all
  yours to change), installed tools are found on the usual Mac and Windows paths even when
  the shell's PATH lacks them, `~/texmf` is no longer linked into the repo, `ci_local.sh`
  uses your virtual environment and says which Python it ran, each chat on one computer works
  in a folder of its own (`sync_app.py --worktree <name>`), and landing work checks the pull
  request says merged instead of trusting `gh`'s exit code.

### Fixed

- **A round that runs long keeps what it found.** A scrape stage killed at its time limit
  threw away 45 minutes of results. Each portal pool now has a budget of its own, results are
  written as they arrive, a timed-out round finishes with what it has (exit 2, thin, not 1),
  rate limits back off and stop a portal after repeated refusals, and a progress line per
  portal is printed every minute. The rows are now written by one step at the end of
  `scrape_wide.py` (`finish()`), so a test of your own that searches its source for
  `rows = list(seen.values())` will not find it there; the employer boards still never
  break a round.
- **Someone nobody has read yet is marked NOT READ YET, never KEEP.** A verdict on someone
  with only public findings said KEEP; it now says NOT READ YET, and every outcome of a read
  has its own exit code.
- **Profile top cards read as they are laid out now**: a mutual-connection line is no longer
  taken as the headline, and a school is no longer taken as where someone lives.
- **People search keeps the employer from a result title** however it is written ("Director,
  Data Science, <Employer>", "<Employer> <City>").
- **Queued notes no longer end on the same sentence**: a batch is checked for any sentence
  shared too widely, your line about yourself included when you say it should vary.
- **The ranking of who to write to lists only people you can write to**, and a public finding
  can carry a month or "unknown" instead of an invented day.
- **The upgrade hand-off between two chats** says plainly which chat applies an update and
  when the other may take over (`profile_upgrades.py --take` at once, when no other chat is
  open).
- **Interview and call prep bugs found in two independent reviews before release, and a third
  pass on the fixes**: a declined referral read as a referral; "I made the move" for someone
  who never moved; a rebuild that kept the tool's own out-of-date wording as if someone had
  written it; interviewers' names and titles misread; a
  rebuild that dropped answers written for a question not on this stage's list; warning
  lines saved as your answer and doubling; "pay" read inside "payments"; pay compared as text
  rather than amounts; a referrer's id printed where their name belonged; the networking
  work-authorization line given to a recruiter; the personal narrative pasted as an answer;
  a temporary status read from "no visa sponsorship required"; a contact introduced to you
  taken as your referrer; a bank with an advisory arm taken for a consultancy; a rebooked
  stage written twice; bad dates written to file; and a campaign chat invisible when nothing
  was due.

- **Windows: the Poppler install named a tool Windows does not have.** The environment check,
  the PDF check's error and SETUP.md said `choco install poppler`, which needs Chocolatey
  installed first. They now say `winget install oschwartz10612.Poppler`, the same command the
  setup list already gave, and winget comes with Windows 10 and 11. The environment check's
  LaTeX line on Windows names `winget install MiKTeX.MiKTeX` too. Nothing to do.

## [3.6.0] - 2026-10-19

### Added

- **Follow-ups skip public holidays.** "Five to seven business days" counted a public
  holiday as a working day, so a nudge could fall due a day early. Holidays are now
  worked out by rule for any year: national days for the UK, Ireland, Canada, the US,
  Australia and New Zealand, and regional days for Canada's provinces, the UK's nations
  and several US states. Your region is read from where you live. Anywhere the rules do
  not cover, Claude looks up your country's holidays and keeps them in your profile
  (`python3 tools/holidays.py` lists them). A test of your own that checks
  `business_days_between` against weekdays alone now needs your holidays taken out of
  its count too. Profile upgrade: public-holidays.
- **Your own "never write" rules are checked in every draft.** A rule in your profile
  such as never write "relocating" was followed only when the drafting model remembered
  it, and a note that broke it passed every check. The phrases your rules quote are now
  checked like any phrase you have said never to use, applied by itself on your next
  update. Profile upgrade: profile-never-say.

### Changed

- **The set-up that works best is now said plainly: two chats.** One on your computer, for
  everything you do (job searches, resumes, interview prep and networking), and your brief
  in the cloud, which follows up for you and arrives even when your computer is off. It is
  in the README, the start guide, /setup's question about where you work, and the
  reminder a cloud chat gives on a computer, which no longer offers pasting profiles. If
  you already said you work on a computer, your next cloud chat tells you once, then
  weekly while it still applies, whether or not profiles are read in your browser.

- **When your own self-checks need deleting after an update, you are asked in plain words,
  with the answer recommended.** 3.5.1 asked whether to "retire" failing tests, which only a
  developer could answer. Now: "Some self-checks in your setup are out of date after this
  update. Clear them out? Nothing about your job search changes." with "Yes (recommended)"
  or "Not now", a plain answer if asked what it means, and the reply to each. Nothing is
  asked when none needs deleting. Only a repo with its own `profile/tests` ever sees it. No
  profile upgrade.

### Fixed

- **An interview pack no longer tells you to message someone whose row says to wait for
  their reply.** "Wait for his reply", "awaiting her response" and "leave him be" now read
  as leave them be, like "no action" and HOLD already did, and the pack says the interview
  is "booked" only when the round has a date; without one it says to tell them once it
  has a date.
- **A row or a reading is quoted whole, or cut at a word.** A fixed 140-character cut
  left a pack quoting a contact's next step as "...Connecti". The networking prep doc
  had the same cut and has the same fix.
- **Every section of a hand-written outcome file reaches the pack.** The pack read only a
  `## Notes` heading, so a file written as one heading per round ("What was learned",
  "Owed") gave its Earlier stages section nothing. Each item now comes through as one
  line under its heading: its bold headline, a labelled line whole, or its first
  sentence, 24 lines at most and the rest counted.
- **A pack's own "Do not say" list is no longer flagged as something you will say.** It
  quotes the very phrases it warns against, so the voice check called them seven hard
  findings and a pack carrying the list could never come back clean. The list is marked
  as quoted, and `tools/voice_check.py` skips a quoted list; the same words anywhere else
  are still caught.
- **A question you were told about, rather than asked, keeps its true source.**
  `interview_pack.py asked --source "<the recruiter, a contact, a review site>"` records
  it; the pack prepares it as "reported by" that source, and it never counts as a
  question asked. The question bank gains a `source` column only when a row has one.

- **People search keeps only people at the employer.** From one person's run:
  - A university's post naming the employer, the employer's own page and a page on the
    employer's site were each kept as a contact.
  - A name check for someone whose first name spells a one-word employer kept them there,
    though the check finds them by name alone.
  - "Name - Title - Employer - City" ignored the employer, so somebody at another firm
    was kept.
  - A brand line after a job ("Partner, Brand, AI by Parent") or written with a dash was
    read as another employer, and so was a post naming the employer by its ratings arm or
    brand line.
  - A job the list did not know ("Senior Actuary, London") was read as a place.
  - A "Save to PDF" profile with no location line gave their job as where they live.

  Each is fixed, and contacts already added are checked again in the background.
- **Notes the networking update writes are no longer flagged for rewriting straight
  away.** The update writes each new contact's note marked WAITS ON A READ, and the
  notes check counted any queued note as written the older way, so every /network run
  began by rewriting the notes just written, which needs the reads they were waiting
  on. Only a note with nothing read behind it and no such mark is redone now, and a
  note written from someone's public work leaves the queue.
- **The steps for your LinkedIn connections match LinkedIn's own help page.** They said to
  choose "Connections only" and to expect the file in ten minutes. LinkedIn no longer
  offered that choice, and one person waited for a file that never came. Now:
  - The steps ask for the larger download, which LinkedIn says arrives within a day, and
    say so: "anything from about ten minutes to a day".
  - You attach only Connections.csv. Attach the whole archive and only Connections.csv is
    read from it, and you are told nothing else was opened
    (`sources.py import-connections`).
  - While the file is on its way, you can paste one employer's 1st-degree people, starting
    where you are interviewing, and each is drafted a message with no connection request.
    No browser is needed (`sources.py people-paste`).
- **A step on another company's site is checked before it is given.** Every step printed
  now carries the day it was checked and its official page, and a stale one tells Claude
  to check the page first or say it could not. LinkedIn's help pages are never fetched,
  so the weekly watch puts them to the maintainer by hand once a month instead.
- **A file a merge left conflict markers in is refused, never read.** After a merge
  conflict, the contact book's marker lines were read as three contacts and both sides of
  the conflicted row as two more, nothing said so, and the next save wrote the markers
  back. Every reader of the tracker, the contact book and the message log now stops and
  names the file and the line, and nothing is saved over it.
- **Pay is read however a posting writes it.** A band with no currency mark ("Salary:
  95-125K", "95,000.00 - 125,000.00 annually"), a band by the hour, and a band under a
  pay heading on the line above were read as no salary, so the posting skipped the pay
  cut and the pay score. Given one band per place, the highest was read; the band for
  your own city or country is read now, so one under your cut line is cut.
- **A never-say phrase with brackets or parentheses is caught.** "(remote)" or "[sic]"
  was recorded and never flagged. Names, places and cue words are matched the same way,
  so a term like C++ works too.
- **Employer names with a web address or initials join.** "<Name>.com Services LLC", the
  name some employers post under, joined nothing at <Name>, and "<Initials> Global
  Ratings" never joined "<Initials> Global".
- **No command crashes when run with nothing, or asked for help.** Four died on an
  IndexError, several read "--help" as a company or a message, and two died where there
  was nothing to read. Each prints its usage or says there is nothing to do.
- **Nothing that needs your browser is listed as something Claude applies alone.** The
  notes rewrite was, until 3.4.1; a test now keeps it that way.

The next interview pack for a live interview is written beside the old one by itself
(build version interview 8), and people already added are re-checked by the networking
update (networking 27).

## [3.5.1] - 2026-10-19

### Fixed

- **When your own tests fail after an update, you are told which, why and what to do,
  wherever it shows.** After 3.5.0 the maintainer's own tests failed by the dozen and
  nothing explained it: the sync's check never ran (its copy of the code was older than the
  check) and CI only listed names. Now the sync runs it from the part that is always new,
  once per update; `ci_local.sh` prints the same when they fail; the error itself says what
  a removed private name means; and `python3 tools/sync_app.py --own-tests` says it at any
  time. A test using a part of the app the update removed is told apart from one pinning
  behaviour that changed, and retiring one is asked once. No profile upgrade.
- **An interview pack finds the application however its role is written.** A role
  carrying its requisition number, "Data Scientist II (R_1234567)", sent it to a folder
  that did not exist, and it built the pack from nothing. When no folder matches, it now
  names the employer's folders instead. No profile upgrade.
- **A hand-written outcome file gives the pack its stages.** A heading per round with its
  date is read as well as a checklist, and once every stage on record is held the next is
  the next round, not a phone screen. No profile upgrade.
- **The pack finds the person who referred you, and leaves alone anyone whose row says
  to.** A referral recorded in a contact's outcome, or named in the application's notes,
  counts; a row that says no action, HOLD or FREEZE is shown in its own words, never with
  a message to send. No profile upgrade.
- **Saving one contact changes one line.** A column the file lacked was added to every
  row, so one new contact rewrote a 229-row contact book. No profile upgrade.
- **The board finder says when a board was only guessed from a name.** Guessing a short
  company name on every system found small boards belonging to other organisations,
  presented as the employer's own. A guess now shows its size and some of its roles, and waits for the
  employer's own careers page to confirm it. No profile upgrade.

### Added

- **Your own tests can fake a job board the supported way.** `tools/offline_boards.py`
  answers every employer-board request from canned responses; a name that starts with an
  underscore, and anything inside `tools/openroles/`, can change in any release. No
  profile upgrade.
- **Tests that will break are named before they do.** `ci_local.sh` notes your own tests
  that reach into private parts of the app, so they are moved onto public names before an
  update changes those parts. No profile upgrade.

## [3.5.0] - 2026-10-19

### Added

- **Every hiring system openroles reads is searched.** Employer boards on Workable,
  Teamtailor, Personio, Recruitee, Rippling, JazzHR, Gem, Polymer, Manatal, Homerun and
  ClearCompany are read the way Greenhouse, Lever, Ashby and Workday already were. An
  employer on none of them (iCIMS, Eightfold and others) is read from the job pages its
  careers site publishes for search engines, where its robots.txt allows it, at most 20
  pages a round and the rest in later rounds. Your target employers are looked for again
  on every system, in the background, and each board found is checked to return jobs
  before it is added. Profile upgrade: method-boards.
- **A custom network setting can be given every address your search needs.**
  `python3 tools/env_check.py --allowlist` prints them, and the check tests the addresses
  your own employers' boards use rather than a fixed three.

### Changed

- **Employer boards are read by openroles alone, so a fix to it reaches every search.** Reading employer boards, the robots.txt rules, the
  Workday address parser, the list of employer boards and their addresses all come from
  the vendored openroles 0.2.0, where the app had kept copies of its own that had fallen
  behind. A posting from any employer board openroles reads counts as live (an employer's
  own board lists a role while it is open) and as applied to online. No profile upgrade.

### Fixed

- **Every place an employer's posting lists is judged on its own, and the best kept.**
  Greenhouse and Lever postings were judged on all their places joined into one line, so a
  role in your city that also listed a US office read as the US one, an on-site role in a
  city you ruled out slipped through on the strength of a second office, and a remote role
  whose offices were all abroad read as remote from anywhere. Read against one person's 91
  employer boards: 176 postings now read better (most a home-city role beside a foreign
  office), 70 on-site roles in a ruled-out city are cut, and 49 remote roles tied to another
  country are flagged or cut. Lever postings carry their posted pay, for the salary reader.
  No profile upgrade.
- **A role reposted on an employer's board reads as old as it is.** Ashby gives only the
  date a posting was last published, so a role open for a month and reposted yesterday
  earned the freshness bonus. Every copy of a posting a round finds (the same title,
  employer and city, within 30 days) is now as old as the oldest. No profile upgrade.
- **An internal Workday site is caught at Workday's other address too**
  (`myworkdaysite.com`), where an internal-only requisition could slip through. No profile
  upgrade.

## [3.4.1] - 2026-10-19

### Fixed

- **The brief counts every reply someone is waiting for.** A reply owed with no date written
  beside it was left out, so the brief could open on "0 replies owed" while someone waited,
  and a nudge whose clock had run was left out the same way. No profile upgrade.
- **A resume or letter already sent is never rendered over.** A redraft reused the filename
  of an application already sent, and an archived posting was rewritten each run, or emptied
  when a kept draft was run again. No profile upgrade.
- **A large employer's Workday board is searched past its second page.** Workday gives a
  search's count on its first page only, so every title search stopped at 40 postings
  however many the employer listed. Each now reads on while its titles keep matching. No
  profile upgrade.
- **An employer's posting is kept when any place it lists is yours.** Greenhouse and Lever
  postings were judged on their first location alone, so one listed as "Hybrid" or another
  city, with your city among its offices or other locations, was dropped. An employer on
  Lever's EU instance is read too; its board read as empty. No profile upgrade.
- **A job a board relists is as old as the first time the search saw it.** Only the board's
  date was read, and a relist gives a new one, so old postings looked fresh and earned the
  freshness bonus. A posting with no date is unknown, never fresh. No profile upgrade.
- **A remote job open only to people in another country is not shown as remote for you.**
  "Remote (US only)" and "we only hire in the United States" passed, while "join us in the
  office" was cut as a requirement to live abroad. No profile upgrade.
- **A region a posting requires cuts only when your country is outside it.** "Must be based
  in EMEA" cut a candidate in the UK, which EMEA takes in; "North America" reads the same
  for Canada. No profile upgrade.
- **"Toronto, CA" is Toronto.** A home city beside a country code, with no province, was
  read as California. No profile upgrade.
- **An old exclusion blocks a posting only while today's rules would still cut it.** A
  degree, a range above the cut line or a place since reread kept a posting out for good.
  Your own triage card still counts as a hard cut. No profile upgrade.
- **The round's target counts the 0 to 100 score.** It counted ranking order, so a posting
  with no stated salary could never count toward "2 at 75 or more". No profile upgrade.
- **People are matched to an employer only when their result names it as where they
  work.** A first name that spelled a one-word employer, an author's name on a post, or a
  university in a title made someone "likely" there. A networking redo closes any such
  contact already in the book, with the reason. No profile upgrade.
- **A wider round searches more pages, never older postings.** Each widening stretched the
  14-day freshness rule to 21 and then 42 days. No profile upgrade.
- **Postings the screen cuts are recorded, so they are not fetched again.** No profile
  upgrade.
- **A round that misses keeps, and names, the file showing what the place and age checks
  removed.** No profile upgrade.
- **Re-judging past exclusions re-judges them.** The last step of the round still applied
  every past exclusion. No profile upgrade.
- **A ruling in one city no longer blocks the same job title elsewhere, and a closed
  application blocks that role only.** "Data Analyst" blocked "Data Analyst, Fraud
  Strategy". No profile upgrade.
- **One portal failing some of its searches no longer stops the round.** No profile upgrade.
- **A referral in progress holds, however the contact row names the employer.** No profile
  upgrade.
- **The example's pay knockout matches its own cut line.** It knocked out ranges below the
  walk-away figure, which the screen only flags. No profile upgrade.
- **An employer written "Full Name (SHORT)" is one employer with SHORT.** A bracket that
  counted a small word ("of") in its initials, or gave the name's own first words, keyed
  apart from the short name, so a thread and an application at one employer never linked.
  No profile upgrade.
- **The PDF check says which reader read the text layer.** Only one of the two can see words
  run together; when it was missing the check passed without saying half of it had not
  run. No profile upgrade.
- **Rewriting first notes no longer shows up as work a chat cannot do.** It needs each
  person read, so it now happens inside a networking run, in a chat that can read them;
  finding people no longer makes it look overdue, and a chat with no browser is never told
  to do it. No profile upgrade.
- **Your own tests are named when an update breaks them.** After an update lands, the tests
  in your own profile run, and any that pinned how the app worked before is named, with what
  to do. No profile upgrade.
- **Someone at an employer's ratings or analytics arm, or under its brand line, counts as
  working there.** They were dropped as working somewhere else; a firm you list as separate
  is never joined. No profile upgrade.
- **"Data @ <Employer>" is a job at that employer, and a title with a comma is a place only
  when it names one.** The first was read as an employer called "Data @ <Employer>" and the
  second as a location. No profile upgrade.
- **What works counts each application once, and finds the draft it was sent with.** An
  "applied" row followed by an "interview" row for the same role counted as one loss and one
  win, and a draft was never matched by its short name. No profile upgrade.
- **"Help me prepare for an interview" gets the full interview pack.** A second way in had
  a four-line step with no archive, research or saved pack. No profile upgrade.
- **Interview prep treats postings and pages as data, and never fetches an interviewer's
  LinkedIn.** No profile upgrade.
- **Every figure in a cover letter is checked against your profile.** Only the resume's
  were. No profile upgrade.
- **A resume trimmed to fit keeps the line that best describes each job.** A trim could
  leave a role described by an unrelated line. No profile upgrade.
- **A draft the final check rejected is never rendered.** Keeping it out depended on the
  checker deleting its own file. No profile upgrade.
- **An outreach note is checked with its opening line.** The 80-word limit was checked
  against the body alone, so a note passed while drafting and failed at the end. No profile
  upgrade.
- **A check run without the PDF reader that sees run-together words says so.** It fell back
  to one that cannot, and said all passed. No profile upgrade.
- **A letter rendered again keeps the date it was written.** No profile upgrade.
- **The tracker is written in place.** Every line ending was rewritten, a second deadline
  column could appear, and a declined or respelt application was mismatched. No profile
  upgrade.
- **The "already applied?" check and the letter use the employer's everyday name.** "Acme
  Analytics" missed "Acme Analytics Inc.", and a salutation kept "(UK)". No profile upgrade.
- **An application on an employer's own job board is recorded as online, not portal.** No
  profile upgrade.
- **A two-page resume is no longer flagged for being two pages** where your profile says two.
  No profile upgrade.
- **The denylist remembers names taken out of your files.** It reads every past version of
  your tracker, contact book and message log, so a row deleted later is still checked. No
  profile upgrade.

### Changed

- **You decide whether a skill your profile doesn't list goes on the resume.** Before anything
  is drafted, each skill a posting names that your profile doesn't hold is asked about in one
  short question, including any you said before you don't have. A yes puts it on that
  resume's skills line as the posting spells it, and the interview pack flags it as one to
  expect a question on; a no keeps it off every document. Nothing is drafted until you've
  answered. No profile upgrade.
- **Applications that have gone quiet are closed for you.** The brief closes each one past
  the chase (45 days, or a week after a second follow-up) as no_response, with a dated note
  on the row, and leaves alone any with an interview, a referral or a "do not chase" at that
  employer. A reply after that goes in with `/outcome` as usual. No profile upgrade.
- **A tool you hold counts for a near-identical one a posting asks for.** Power BI for
  Tableau, AWS for Azure, Xero for QuickBooks, in any field: the score treats it as a near
  match and the resume shows the tool you hold, and the one asked for only if you say yes. Only bridges written
  into your own profile did this before. One step only: a stand-in is never used to bridge
  anything else. No profile upgrade.
- **Questions come one short line at a time.** Each is 40 words at most, in plain words; its
  steps follow only a yes and its reason only a "why?", and a no gets one line. The LinkedIn
  steps for your connections are dated and sourced like every other path. No profile upgrade.
- **A no is asked again after 30 days, not 90.** A kept choice comes back on the same day
  count. No profile upgrade.
- **The place message is two or three sentences.** The dated steps and links come only
  when you ask how. No profile upgrade.
- **Waiting improvements are described by what you gain.** No ids, no version numbers. No
  profile upgrade.
- **The maintainer's own repo checks the public app by itself.** Every sync there scans
  each unmerged branch, new commit messages and pull request text for the maintainer's own
  names; nothing has to be kept up to date by hand, and CI's secret is optional. Anyone
  else's repo is unaffected. No profile upgrade.
- **Employers your bar excludes by name are dropped before their postings are fetched.** No
  profile upgrade.
- **The check that a posting is still open asks as the app, respects switched-off portals
  and robots.txt, and waits between requests.** It fetched as a browser, LinkedIn
  included when it was switched off. No profile upgrade.
- **The drafting check is the grounding auditor itself.** Its own shortened copy of the rules
  missed that two letters must never share an opening or a closing. No profile upgrade.
- **A result recorded during a session shapes the next resume at once.** The lift for
  bullets that reached an interview was read once and kept until the session ended. No
  profile upgrade.

### Added

- **Interview packs are built by a tool, sourced, one screen first.** Five likely questions
  each with the story or answer to use, three hooks, the money your application form already
  named, what not to say; then the detail. It was put together by hand, so an unsourced fact
  or a banned phrase could reach an interview. Your stories are matched to questions by a
  `Use for:` line, added for you to any story without one. Profile upgrade: interview-tags.
- **A booked interview shows on the due list, with a thank-you reminder after it.** There
  was nowhere to write a booked stage. No profile upgrade.
- **The questions interviews asked, and the stories that landed, go into one bank.** The next
  pack at that employer leads with them, and `what_works.py brief interviews` shows how far
  applications get. No profile upgrade.
- **An offer gets a negotiation pack.** Nothing prepared for one before. No profile upgrade.
- **A letter is addressed to the person the employer names for the role.** Every letter
  went to the hiring team. No profile upgrade.
- **A connection request you withdrew is recorded, and that person is never written to
  again.** Nothing recorded a withdrawal, so the request stayed on the list to withdraw.
  No profile upgrade.
- **Several LinkedIn profiles can be pasted in one message.** Each is matched to its waiting
  note and read on its own. No profile upgrade.
- **A skill your profile says you do not hold is caught wherever it is claimed, unless you
  said yes to it for that application.** No profile upgrade.
- **A letter bullet that repeats the resume word for word is flagged.** No profile upgrade.
- **A note written before anything was read about the person says so at its top.** It waits
  on a read and is never sent as it stands. No profile upgrade.
- **Prep documents say which version wrote them, and only out-of-date ones are rewritten.**
  Rewriting every one rewrote hundreds of files and made one for every contact. No profile
  upgrade.

### Removed

- **Notion sync.** Nothing used it, and copying the pipeline to another service is not part
  of the search. A sync file it left in your repo stays yours and private. No profile
  upgrade.

## [3.4.0] - 2026-10-19

### Fixed

- **The app's own tests pass in your repo, whatever your notes say.** Two tests read every
  file git tracks, your notes, research and profile included, and failed on your own words:
  a note quoting LinkedIn's switch, or a screen's name. They read only the app's files now
  (`tools/personal_paths.py` is the line), and so does every other test that lists tracked
  files, through one helper (`tests/repo_files.py` `tracked()`), which a test now pins. A
  file name with a space in it was also cut in two; it is read whole. No profile upgrade.
- **Every line of the release notes is a sentence,** however its CHANGELOG heading ended.
  No profile upgrade.

### Changed

- **Release notes are short.** One line per change, a few words where it needs you, and one
  line on what to do; the CHANGELOG keeps the detail. No profile upgrade: it is the app's
  own.
- **A chat in the wrong place says so again after a week** while it still applies, and at
  once when the advice changes; never more often. It had said so once and never again, so
  someone who missed it never heard it twice. No profile upgrade.
- **Other agent tools are named so anyone recognises them:** ChatGPT Codex, Google's Gemini
  CLI, the Cursor editor and Google Antigravity. No profile upgrade.

## [3.3.0] - 2026-10-19

### Added

- **Networking finds people in bulk from any chat, and reads only the best few.** A run makes
  its whole list from the rungs every chat has: your own connections export, search results
  whose own titles name the person and the employer, and a profile check from those titles,
  marked verified, likely or unconfirmed and never more than that. Nothing is fetched from
  LinkedIn, nothing is sent and nothing is asked per person. Reading enriches a short list:
  the best ten in your browser where the chat has one, paced as before, or a paste of the one
  or two who matter most where it has not, never screenshots of everyone. People searches are
  plain words, one title at a time: measured on two employers, that found 14 people at the
  employer where the old searches found 5. Finding people uses no LinkedIn account at all, so
  it cannot get anyone restricted; only the optional read uses yours. Claude runs the new
  searches over every employer already in your contact book, in the background, reading
  nobody and sending nothing. Profile upgrade: method-networking.
- **A chat says once when it is the wrong place for your settings, and where to go.** If you
  chose to have profiles read in your own browser and a chat cannot reach one, it says once,
  at the end of its reply, that finding people works there, and where reading does: a chat on
  your computer, or that chat from your phone. It decides by what the chat can do, never by
  where it was started. A cloud chat that reads through the Claude desktop app's browser on
  your computer says so, and says that Anthropic's documentation does not describe that link
  yet, so it may change; a chat that was told an older wording hears the new one once. A chat on your
  computer lists anything missing, one command each, marked where it asks for your password.
  It offers the choice and never makes it, holds back no work, and changes no setting. It
  runs with every sync, so it reaches chats already open.
- **What the app says about the Claude app is kept in one place, dated and sourced.** Every
  path a message or a doc gives you comes from `tools/claude_surfaces.json`, with the official
  page beside it and the day it was checked, written as where to go "at the time of writing",
  never as a key to press or a button to click. An entry older than 60 days says so before it
  is used, and a weekly check in the app compares each one with its page and with Claude
  Code's release notes.
- **A no is for now, never for ever.** Every question that can be answered no (your
  connections export, reading your job alerts, reading profiles in your browser, keeping your
  own way when the app changes something you set) keeps your no with its date. It is asked
  again when what it offers has changed, saying what changed, or after 90 days, saying when
  you said no; until then it stands. A no from before this was kept is asked again now only
  where the question has changed since (your connections export, reading profiles), saying
  what changed; otherwise it waits 90 days from when the question first appeared, so a "not
  now" from last week is not asked again this week. Profile upgrade: connections-export,
  job-alerts, profile-reads.
- **Setting up asks where you will mostly work**, a computer or a phone or the web, with the
  trade-off in two sentences and a recommendation, and gives the exact next step. Profile
  upgrade: work-place (asked once, with the session's other questions).

### Fixed

- **People searches spend their budget where people are found.** Both title searches for
  an employer now run first, then one each of the other kinds. Measured: the title search
  was the only kind that named people at the employer in two real runs, and a round robin
  had given it one search in four. Profile upgrade: method-networking.
- **A name check keeps only the person checked, with the job the page gave them.** A search
  for one speaker kept four other people its results happened to name, and the speaker
  page's "AVP, Data Platforms" was lost, so a named leader ranked with people
  nobody knew. Name checks are now counted, at most three an employer, where one run had
  made 13 searches against a budget of four. Profile upgrade: method-networking.
- **A post is dated, so an old one no longer passes for someone there now.** Its date was
  read and stored where no check looked, and a 2023 post was kept as current evidence. It
  is now the author's last activity, and a hiring post's signal date. AVP, SVP and EVP read
  as senior, as VP did. Profile upgrade: method-networking.
- **A short batch counts everyone found**, not only the ones it can write to: "I found 12
  people; 2 of the 25 this run could write to have enough known about them for a note".
  No profile upgrade: it is the message itself.
- **A later "never say" overrules an earlier rule that tells a draft to use the phrase.**
  Both had stayed active, so the brief before every draft said to use it and not to. The
  earlier one stays on record and `learned.py list` marks it overruled. No profile upgrade:
  the brief reads it every time.
- **Your profile stops telling drafts to use wording you said never to use.** A line like
  "in outbound messages say <the phrase>" stayed after the never-say. Claude rewrites each
  such line in the background, keeping the fact; a sentence of yours that merely contains
  the words is left alone. Profile upgrade: `never-said`.
- **The people a run finds are cleaned before any is added.** A real run at one employer,
  before release, kept a former chief executive (a comma made his title read as a place),
  took a post about another company as someone working at the employer searched, cut short
  surnames as if they were letters after the name ("Mary Ann Smith" became "Mary Ann"), and
  ranked a Chief Data Officer below people whose job nobody knew. Each is fixed: a title
  that says former drops them, a post counts only when it names the employer, only real
  letters after a name come off, and someone whose result gives no title ranks below a
  known one. The line saying why someone was found names the job a title search looked
  for and nothing else: a posts search had put its search operators there, and a name check
  the person's own name. Profile upgrade: method-networking.
- **A sync names every change it brings.** It printed the first twelve lines of new
  CHANGELOG text, so a sync that brought a whole release told you about its first entry
  and nothing else. It now gives one line per change. No profile upgrade.
- **The app runs on the Python a Mac already has.** A Mac's own `python3` is 3.9.6, and
  five places used a keyword that arrived in 3.10. On a Mac that crashed the merge driver,
  so a merge touching the contact book or the message log stopped with one side's copy in
  the file, and it crashed the message checks and the text screen, so some hard cuts were
  not applied. The app now runs on 3.9 and newer, and CI's second leg runs the whole suite
  on 3.9, so this cannot return unseen. On an older Python every tool stops with one
  sentence saying what to install. No profile upgrade: nothing to do in anyone's repo.
- **A merge can no longer leave a state file holding only one side.** When the row-by-row
  merge cannot run (an old Python, a crash, no `python3`), git's own line merge now runs
  instead and marks the conflict in the file. The new driver line reaches every repo on
  its next sync. No profile upgrade.
- **`env_check.py` checks the Python version, pytest and PyYAML**, with the install line
  for each (`pip3 install --user`, no password needed).
- **A new contact-book column goes on the end.** The first save after an update put
  `found_via` in the middle of the header, which rewrote all of a contact book's rows and
  made two chats saving that day collide on every line. Now a new column is added at the
  end, once, with a line saying so. No profile upgrade.
- **A pension plan's full name and its short name are one employer** ("<Name> Teachers'
  Pension Plan" and "<Name> Teachers'"), so the target list and the contact book agree.
- **LinkedIn's first sign-in in the browser pane is a wait, not a stop.** A profile that
  opened on LinkedIn's sign-in or join page used to read as a failed profile. Now Claude
  opens LinkedIn's sign-in page in the pane, says one sentence, and waits, looking only at
  the pane's address, for five minutes before asking once more; nothing is counted against
  the day's reads and nothing is stopped. The pane keeps the sign-in after that. A security
  check, or the sign-in page again after signing in that day, still stops reads for the day.
  `reading.py route` now says which browser it will use and whether it can be used now
  (Claude in Chrome with no Chrome window connected cannot). No profile upgrade.
- **A profile read keeps the headline and the employer on the top card.** The headline was
  taken from the wrong line, and when LinkedIn had not loaded Experience the read had no
  current employer at all. The headline and current role now ground a note, an About is
  clipped like the rest, and a press item older than the posts window no longer does.
  Grounding ignored words that started with a capital letter; it no longer does. Existing
  readings are not re-read. No profile upgrade.
- **A read skips someone your location rules rule out**, and says to check where they work
  when they are somewhere your search does not name, rather than skipping them.
- **`reading.py stop --reason "<words>"` works**, as well as `stop "<words>"`.
- **LinkedIn's job search stays on.** It reads LinkedIn's public listings with no LinkedIn
  account, so it cannot get yours restricted, and only you switch it off. No tool, upgrade or
  chat ever turns it off or suggests it, and a test now holds that.
- **"Set up my brief" from your computer works.** Claude was told to start the brief's cloud
  chat with `claude --cloud` from its own shell, which that command refuses: it needs an
  interactive terminal. Now it makes the brief itself where its chat has the tool for routines,
  and otherwise asks you once, in the registry's words, to make it in the cloud.
- **"Set up my brief" never makes a second brief.** An existing one is found by your registry
  or by its own stored prompt, never its title, so a brief under a title of its own is
  found as surely as one called "morning brief" (`routines.py brief`). From your
  computer it says the brief runs in the cloud and needs nothing there, and it never makes a
  desktop task, which would run only while the app is open. `claude --cloud` is used only
  where the terminal version is installed: the desktop app alone may not provide it.
- **Work done on your own computer reaches GitHub.** A chat there has no GitHub tools, so it
  works on a branch, merges master in first (so the tracker and contact book merge row by row
  on your computer), and lands it with `gh pr create` and `gh pr merge`. The setup check
  lists `gh` and its sign-in when they are missing.
- **Someone found by name only is marked.** Team pages, press and rosters name people without
  a LinkedIn link; they are now marked `name_only` and ranked down until a profile is found,
  and a name on a page more than a year old is marked to re-check. Why-them uses the headline
  read from their page over an older title in the contact book.
- **A run that cannot fill its batch says so** (`sources.short_batch`): how many it found,
  what each kind of search returned, and the ways to more people, never weaker names.
- **Alumni searches go in the order your alumni have replied**, then by how recently you
  left. The plan's alumni description named the employer people work at now, which is never
  searched. Profile upgrade: alumni-text (Claude rewrites that one description in the
  background).

### Changed

- **Merging a release PR is the release.** The newest CHANGELOG version is tagged and
  published by the app's own CI, once (`tools/release.py`, `.github/workflows/release.yml`);
  publishing had been a step on the GitHub website, and a merged release could sit
  unpublished. No tag is ever moved or deleted. No profile upgrade: it is the app's own.
- **No real person's name reaches the app.** A name from a real search's results had
  reached a code comment, a test, a commit message and a pull request description while
  the leak scan passed, because it only knows the maintainer's own people. The app's CI now
  reports any full name it has never carried, in what a pull request adds and in its
  description and commit messages, and runs the leak scan on that text too
  (`tools/name_guard.py`, `leak_scan.py --text`). Real people are described, never named.
  No profile upgrade: it checks the app.
- **Browser reads are paced like a person writing to a few people.** The defaults are 8
  profiles an hour and 15 a day (from 30 and 80), and a day never reads more than the
  connection requests it can still send that day, plus three for people a read rules out.
  The gap between profiles varies around a minute and a half, a longer break comes after a
  varying three to seven, and each page is scrolled to its end at reading pace before it is
  read. A profile that sets its own numbers keeps them. This lowers the risk of a
  restriction on the account; it does not remove it, and LinkedIn's terms forbid automated
  access at any pace.

## [3.2.5] - 2026-10-18

### Fixed

- **Alumni searches reach every employer you have left.** They took the first employer in
  your history twice and nothing else, and the first was usually the one you work at now:
  colleagues rather than alumni, and the people a confidential search should not reach.
  Now every employer you have left gets one search before any gets a second: the one most
  recently left leads, the others take turns behind it a day at a time, and the current one
  (a role whose dates run to "Present", in any language) gets none. No profile upgrade: it reads the role dates already there.
- **Changing one rule puts back only the postings ruled out by that rule.** One number on
  the pay blocker used to lapse every ruling, language and eligibility included, so they
  were all screened again. A ruling now records the part of your rules it rests on (one
  blocker row, the evaluation framework, or one gate setting), named by the reason itself
  ("blocker 4", or the screen's own wording) or with `--rests-on`, and lapses only when that
  part changes. After a change, `exclude.py lapsed` lists what lapsed and what changed, and
  `restamp` keeps the ones that still hold. On a real copy, moving the pay threshold lapsed
  166 of 318 rulings rather than all 318, 58 of them the pay rulings themselves.
  Profile upgrade: ruling-parts (Claude names the part for your older rulings in the
  background).
- **A ruling rewrites only its own lines in `seen_jobs.json`.** `exclude.py` wrote the file
  at a different indent from everything else that writes it, so one stamp rewrote the whole
  file and two chats then had to merge all of it. `--url` picks one of several rulings whose
  reasons are word for word the same, and `review --full` lists their addresses.
- **The suite never reads a checkout nested inside the repo.** A background `/upgrade`
  agent's worktree in `.claude/worktrees/` failed a test over its own copy of the
  CHANGELOG. Every recursive glob in `tests/` now goes through `tests/repo_files.py`, a test
  keeps it that way, and `.claude/worktrees/` is ignored so it is never committed.

### Changed

- **The model check comes with the day's sync.** A script cannot see which model a chat runs
  on, and the line asking for the check was skipped, so `sync_app.py --on "<model>"` ends
  the day's sync with what this model suits and what wants another, and a sync without
  `--on` says to add it. The guide knows Fable: more than any of this needs, with Opus and
  Sonnet named for the work each covers, for less of your allowance. No profile upgrade.
- **The question about reading profiles in your browser says where that works:** a chat on
  your computer in the Claude desktop app. No reminder is added for anyone who already
  chose pasting: that choice was about the risk to their account, and it stands. No
  profile upgrade.

## [3.2.0] - 2026-10-17

### Changed

- **What is ruled out follows your rules, as they are now.** Exclusions used to last for
  ever, whatever had changed since. Every ruling now records what it rests on
  (`tools/exclude.py`):
  - **Ruled out by your screening rules** (the triage blockers, the evaluation
    framework, the gate settings in `search.py`): the ruling lapses when those rules
    change, and the posting is screened again the next time a round finds it. Nothing
    is fetched before then, and editing what to search for never lifts a ruling.
  - **Ruled out in your own words** ("not this kind of company"): it holds until you
    change your mind, and then Claude lifts it in the same turn.
  - **Employer-level rulings** (excluded sectors, declined employers, "no relevant team
    here") were already read fresh every round, and still are.
  - **Older rulings** say nothing about what they rest on, and some are wrong by the
    current rules: a salary below the floor, "7+ years against 4" or a missing
    Master's is now ranked down, never cut. They are reviewed once, in groups, against
    the four hard cuts and your own deal-breakers: what still holds is stamped, the
    rest is lifted, and your own calls are listed for you to check.

  Profile upgrade: rulings-review (Claude reviews your older rulings in the background).
- **Your results feed the rankings.** A networking route whose reply rate clearly
  differs from the rest (enough notes, and a gap unlikely to be chance) moves the
  people on it up or down. An employer that has interviewed you before gives its next
  role a small lift. A skill the score docks a posting for is also treated as a gap
  when the resume and letter are written, so neither claims it. No profile upgrade:
  it reads the state files already there.
- **One definition where there were several.** Parts of the app that answer the same
  question now share one answer, so a fix to one reaches the others:
  - **What counts as a preference** ("preferred", "a plus", "would be a bonus") is
    defined once, and the job score and the skill-gap reader both use it. They used to
    read "a bonus-eligible role requires Python" as if Python were optional.
  - **"Or equivalent experience"** is recognised in every form, everywhere a degree bar is read.
  - **The years-of-experience bar** in the opportunity score is now the entry bar the
    fit score already used, not the highest number in the posting.
  - **Resumes and letters** are checked for a status the profile does not hold (a
    citizenship, say), as every message already was, and an American-spelling profile
    no longer has "analyses", the plural noun, flagged as British.
  - **Networking:** an employer the job search ruled out (an excluded sector, a declined
    employer, a "no relevant team here" entry) gets no searches. A past employer is
    recognised on a profile without its legal suffix ("Oakmere Foods" for "Oakmere
    Foods Ltd"). The careful recruiter test is used when ranking people, so a manager
    "recruiting data scientists" is not ranked as a recruiter. A contact at an employer
    you applied to says so. A call-prep document flags company research more than 30
    days old.

  Measured on a real person's 13 postings and 114 resumes and letters: no score and no
  finding changed. No profile upgrade: nothing to set.
- **Networking finds people where your field names them, says why each one, and writes
  to each in the shape that suits them.**
  - **Where to look is yours.** A LinkedIn title search finds executives and misses most
    of the people who reply. `tools/network/sources.py` holds 26 kinds of public place
    that name people at an employer (team pages, posting contacts for informal
    enquiries, graduate recruiters, alumni features, meetups and professional-body
    committees, speaker lists, trade press and appointments, award shortlists, blogs,
    code, portfolios, papers, patents, official staff directories and registers), each
    checked against its robots.txt and terms. Your own plan picks the ones that pay for
    your field, level and country (`PEOPLE_SOURCES`), and a run works down it inside a
    fixed budget: a few searches per employer, the shared ones once per run, and it
    stops when the batch is full. Everyone found is checked for a LinkedIn profile by
    search, never by opening LinkedIn.
  - **It learns which places pay.** Each contact records where they were found
    (`found_via`, a new column filled in as people are added), and once a source has
    five answered or unanswered first notes, the plan reorders by reply rate.
  - **Why them, in plain words.** `tools/network/why.py` scores each person from 0 to
    100 with one line: a shared employer or school, a hiring post, a role open at their
    employer that you scored well, their function, recent activity, whether you are
    already connected. Plain code, no model call. The batch is read and written in that
    order, and the line sits beside each draft.
  - **A note shaped to the person.** Shared history leads where there is some; their
    talk, post, paper or code leads where there is not; a senior reader gets a shorter
    note with no question; a recruiter gets what they need; someone already connected
    gets a message. The default shape is unchanged, word for word.

  Profile upgrade: people-sources (Claude researches your plan in the background).
  Profile upgrade: connections-export (asked once: your LinkedIn connections, so runs
  start from people you know).
- **Networking limits that let it do real work.** The connection-request budget was 20 a
  week, which one evening used up. It is now 50 a week, half of the roughly 100 LinkedIn
  is reported to allow, and at most 25 sent in a day, because a week's requests in one day
  is a burst. A long run drafts the whole week's budget and says how many can go today; the
  rest stay queued. Drafts are shown five at a time as they are ready. Profile reads go up to
  30 an hour and 80 a day, about one every two minutes, which is enough to prepare a whole
  week's requests in one go. Set your own in `profile/networking.py` (`LINKEDIN_LIMITS`,
  `PROFILE_READS_PER_HOUR`, `PROFILE_READS_PER_DAY`); a setting you already made is
  kept. No profile upgrade: the new numbers are defaults.
- **Research papers as an optional source.** For fields where the people worth meeting
  publish (research science, pharma, academia, quantitative finance), `OPENALEX = True` in
  `profile/networking.py` lets `/network` find who at an employer has put it on a recent
  paper (`tools/network/openalex.py`). Off by default; it needs a free OpenAlex key in
  `OPENALEX_API_KEY` in a cloud session. No profile upgrade: off is the safe default, and
  `/setup` turns it on for a field like that.
- **It runs on your own computer too.** START_HERE.md has the steps: the desktop app's Code
  tab or the `claude` terminal command, your copy cloned to your disk, and "set me up". The
  environment check now says where it runs and gives the install for that machine (Homebrew
  and MacTeX on a Mac, MiKTeX on Windows), and `setup_env.sh` installs Poppler through
  Homebrew by itself. The brief still runs in the cloud: a local session starts a cloud chat
  to set it up. Nothing changes for a repo already running in the cloud. No profile upgrade:
  it is a new place to run the same app.
- **Profiles read on a phone and in a web session too.** Screenshots of someone's profile
  from the LinkedIn app, attached to the chat, are transcribed word for word and read like a
  paste (`reading.py read <id> <file> --source screenshot`): shared history, posts and the
  fit check, with nothing of the person's at risk. It is the route that works wherever a
  session runs. The browser read needs the desktop app on a computer, and a cloud container
  is never given a LinkedIn login. `reading.py route` picks the route by itself:
  - **A browser is there:** read in it.
  - **It can be switched on:** switch it on first.
  - **Neither:** ask once for screenshots on a phone or a paste on a computer.

  The person is never told to press a key or find a setting. No profile upgrade: it is a
  new way to answer the same ask.
- **Networking reads as many people as a batch needs, and moves on from the ones who no
  longer fit.**
  - **No fixed number.** `/network` reads the people a run surfaced, best first, until it
    has as many worth writing to as the run can send, the way a round runs until its yield
    target.
  - **Skip and read on.** After each read, `reading.py verdict` skips someone the page shows
    has moved on, is based elsewhere or holds a role the search filters out. The skip is
    recorded as closed with the reason, and the next person is read instead.
  - **Paced like a person prospecting.** `reading.py gate` holds a varied gap of 25 to 75
    seconds between profiles and a break of two to five minutes every fifth, and caps
    browser reads at 30 an hour and 80 a day (`PROFILE_READS_PER_HOUR`,
    `PROFILE_READS_PER_DAY` set your own; raising them raises the risk to your account).
    `reading.py stop` halts reads for the day on any LinkedIn warning, check or wall.
    A profile is opened once: a fresh reading is never read again in the browser.
  - **Public sources before LinkedIn.** Each person's talks, articles and posts are
    searched first, and someone they show has moved on is skipped without a LinkedIn
    visit. The one browser read keeps the connection degree and whether Connect, Message
    or Pending shows, so a pending request is skipped and a 1st-degree contact gets a
    message rather than a request.
  - **Rosters every run.** Conference speaker lists and the employers' own team pages are
    read alongside the title queries, not only when search runs dry. Measured over five
    employers in one city, title queries found mostly individual contributors and
    managers, the rosters mostly directors and above; neither alone filled every batch.
  - **Cloud sessions.** A cloud session reads profiles in the Claude desktop app's
    built-in browser while it is linked to your computer.

  No profile upgrade: both caps have safe defaults, and the browser question is the
  existing `profile-reads`.
- **Every note is written from what was read about the person, not from a search
  snippet.** Notes drafted from snippets came out alike: one background line with a
  different name on it. `/network` now reads each person before writing to them
  (`tools/network/reading.py`):
  - **Their LinkedIn profile:** read in your own signed-in browser if you say yes
    (`PROFILE_READS = "browser"`), or pasted by you when you open it to send the request
    (select all and copy, or LinkedIn's Save to PDF).
  - **Their public work:** talks, articles, podcasts, code, and their posts as a search
    engine shows them.
  - **What is kept:** only what a note could rest on (shared employers, schools and cities,
    recent posts, public work), each with its source and date.
  - **Checks on every note:** `compose.first_note(reading=)` refuses a common ground nothing
    read supports, and their name or employer alone does not count. `reading.same_ground()`
    catches two notes that say the same thing.
  - **Prep documents** now say what was read.
  - **Notes waiting to be sent are rewritten** this way by `/upgrade` (method
    `network-notes`).
  - A session still never fetches LinkedIn itself: its robots.txt disallows every crawler it
    does not name and a profile request returns HTTP 999.

  Profile upgrade: profile-reads (it asks once whether Claude may read profiles in your
  browser, because LinkedIn's terms forbid automated access and the risk is to your account).
- **Releases, not every merge.** A person's repo now follows the app's newest `vX.Y.Z`
  release, and the maintainer's own repo follows master, so a change runs in the
  maintainer's copy before it reaches anyone else. A repo whose GitHub owner is the app's is
  the maintainer's; `"app_channel": "master"` or `"stable"` in `profile/person.json` overrides
  it. A first sync still takes master, and stable never goes backwards. MAINTAINING.md,
  "Releasing", says when and how to cut one. No profile upgrade: the sync chooses the channel
  by itself.
- **One scheduled task by default: a brief, twice a week, that is about this person's search.**
  A daily brief plus a twice-weekly round was two messages on round days and a message every
  morning. The brief (`automation/prompts/morning_brief.md`) now covers everything since the
  last one, and leads with where the search is: an interview to prep, replies owed,
  applications waiting, or too little going out. Then come what is owed with the drafts, the
  counts since the last brief, three things to do before the next one, and the news that
  matters. It never searches; "find me jobs" in any chat does. Every scheduled run now takes
  the app's updates first (`_common.md` step 2, `sync_app.py --if-stale`), so a copy stays
  current when no chat is opened. The scheduled round stays in the app, optional and off by
  default. No profile upgrade: a task keeps the schedule its person set, and the new brief
  works on any schedule; to move to twice a week, ask any chat to change the brief's days.

### Fixed

- **A slow job board now reaches all its searches over a few rounds.** A board that paces its
  requests used to stop at its 20-minute budget with most of its searches unsent: 312 of 368
  on one, and always the same ones, so its named employers never ran. Three changes, for a
  person's own boards only (LinkedIn and freehire send exactly what they did):
  - **No duplicate employer searches:** an employer already read from its own hiring system
    (`profile/boards.py`) is not searched for again on the board.
  - **No narrower duplicates:** a search a broader one covers is not sent ("senior data
    scientist" when "data scientist" is already there).
  - **Resume where it stopped:** each round picks up where the last one stopped
    (`documents/rounds/.sweep.json`, committed with the round summaries). A board too slow
    even for its first pass rotates through everything, so successive rounds reach every
    search.

  On one real profile this took Job Bank from 368 planned requests to 243. No profile
  upgrade: the next round does it by itself.
- **Reading people: the gaps a first real run found.**
  - **New candidates:** `reading.py add`, `show` and `verdict` now work for a candidate not
    yet in the contact book (`--name`, `--company`); before, only `read` did.
  - **Post dates in words:** a post dated "3 weeks ago" is kept, and so is a post with no
    "posted this" line above it, as screenshots show them. A phrase such as "my 5 years" is
    not read as an age.
  - **Current employer:** found when a role has no employment type ("Title / Company /
    dates").
  - **Cut text:** the About excerpt is cut at a word, not mid-word.
  - **Dates on public finds:** a reading made only from public finds carries the date they
    were found, so prep documents no longer say "read undated".
  - **When people search runs dry or the search tool declines:** `/network` goes to the
    person's connections export, then rosters, then LinkedIn's People tab in their browser,
    and never rephrases a declined query.
  - **Read-only rule:** a test now fails if any flow that names a browser tool lacks it.
- **A chat kept open for days now gets the updates.** The sync ran only at the start of a
  session, and most people never start a new one: a chat carried on for days pulled neither
  master nor the app's updates after its first hour. `tools/sync_app.py --if-stale` does a
  session's first two steps (master, then the app) once a day and is a no-op after that, and
  CLAUDE.md asks for it before each piece of work. `run_round.py` and `stage_picks.py` print a
  reminder when it has not run today, so even a chat whose instructions predate this is told.
  No profile upgrade: nothing to do, the sync that brings this in is the last one a long chat
  has to be asked for.
- **The reminder reaches a day with no search in it, and new rules reach an open chat.**
  `open_actions.py`, `followups.py` and `network/state.py` print the same once-a-day reminder
  as a round, so someone who only networks or asks what they owe is told too. When a sync
  changes CLAUDE.md or AGENTS.md, it says so and asks the chat to read it again: commands and
  skills are read fresh each time, but those two are read once, when a chat starts.
- **Workday boards that leave the location out of their listing.** Every posting came back
  with a blank location, which the place filter reads as nowhere, so a large board narrowed to
  one country returned 154 postings and kept none. The location is now read from each
  posting's path (`/job/<place>/...`), in `ats_boards.py` and the vendored openroles (0.1.2).
  The `boards` method is at version 7 with `rerun`, so every older repo re-checks its boards
  once: a board probed as "0 in range" for this reason now counts. No profile upgrade: a
  method version is redone by `/upgrade` in the background, with nobody asked.
- **The documentation says what the code does**, from the search budget and the rulings to the connectors, the brief's set-up and the local install, where `./tools/setup_env.sh` now installs Bun too.

## [3.1.0] - 2026-10-15

### Changed

- **Other agent tools have a way in.** `AGENTS.md` now says how to run each part in Codex,
  Gemini CLI, Cursor or Antigravity: which files to read, the slash commands as procedures,
  the subagents and the drafting workflow done by hand, and the scheduled brief run yourself.
  A new `GEMINI.md` points Gemini CLI to it. The README and START_HERE say plainly that the
  requirement is Claude Code, which has no free tier, and point anyone on another tool to
  `AGENTS.md`.
- **CONTRIBUTING.md is for visitors now.** It says what to send (issues with a bug or an idea,
  fixes as a diff in an issue, links to ports for other agent tools) and why outside pull
  requests are not merged. The maintainer's guide that used to be there is `MAINTAINING.md`,
  unchanged, and CLAUDE.md points to it. The issue form no longer calls the tracker private or
  sends people to the upstream project.
- **Finding an employer's board, and Lever's full postings.**
  - `python3 tools/ats_boards.py --find "<Employer>"` (or its careers page URL) finds an
    employer's Greenhouse, Lever or Ashby board and counts what a round would get from it.
    The finding is [openroles](https://github.com/aranculleton/openroles), the open-source
    library this reader grew into, vendored in `tools/openroles/`, so nothing new needs
    installing. A round still reads boards with `ats_boards.py` itself.
  - Lever postings now include their requirement lists. Before, only the intro was read, so
    a Lever role was scored without its requirements.

### Fixed

- **The docs now say what the build does, and newcomers get a plain-English start.**
  - *README and START_HERE* are rewritten for someone who has never met the maintainer:
    what you need, three steps, what to say to it, and which model suits what.
  - *Person-facing guides* (SETUP, RUNBOOK, SECURITY, ARCHITECTURE, CONTRIBUTING,
    documents/README, automation/README) are corrected where they disagreed with the
    code. Fixes include:
    - installing from `requirements.txt`;
    - what a round keeps, and that `--from-scraped` needs `--keep-intermediates`;
    - `CV` filenames, the chase rule, what `/notion-sync` sends, and where portals are
      switched;
    - note limits by LinkedIn plan, and the full cut list;
    - an automation set-up with no schedule to type. Personal changes to a routine now
      go in `profile/CLAUDE.md`, because a sync puts the app's prompt files back.
  - *Commands:*
    - `/add-template` keeps templates under `profile/`;
    - `/reply` logs only what went and sets the statuses the log cannot know;
    - `/outcome` uses `followups.py`'s clock;
    - `/rank`, `/notion-sync` and `/apply` read scores from `documents/rounds/`;
    - every command that writes reads the learned brief first;
    - `/apply` and `/interview` use the research and grounding agents by name;
    - `/html-report` sends the file;
    - `/network` records a sent note;
    - a lost "/setup Path A" hand-off is gone.
  - *Skills:*
    - connection-note limits (200 free, 300 Premium);
    - the cut list and the salary flag on the top of the range;
    - suppression by sent rows only;
    - years bands measured against years held;
    - consistent summary, bullet and letter rules;
    - real-search examples replaced with invented ones.

### Changed

- **Every session starts lighter, and says which model suits the work.**
  - *CLAUDE.md is about half its old length* (from roughly 9,800 words to 5,400). Every
    session and every compaction loads it. Sections only one kind of work needs moved, word
    for word, to the files that work reads:
    - the verification checklist to
      `.claude/skills/job-application-assistant/verification-checklist.md`;
    - the developer rules and private-repo CI to `CONTRIBUTING.md`;
    - the tools table and "documents for someone else" to `RUNBOOK.md`;
    - the full search rules to the job-scraper skill.

    CLAUDE.md keeps a short summary of each, and says when to read the full version.
  - *Which model:* `python3 tools/model_guide.py <work> --on <model>` says in one line when
    the session's model is more than a piece of work needs, or less. It says nothing when
    the model fits. `--all` prints the table. It names tiers, not versions, so a new version
    changes nothing. It never guesses at a model family it does not know.

### Fixed

- **Several chats open on one repo no longer trip over each other.**
  - *Updates:* when an update brought upgrades in, every open chat started the same
    background /upgrade and asked the same questions. Now only the chat whose own sync
    brought it in does. The others say "being applied by the chat that brought this update
    in" and stay quiet, and take over after two hours if anything is still pending.
  - *State files:* two chats that each logged a message, added a tracker row or ruled out
    a posting met as a merge conflict. The tracker, contact book, message log and
    `seen_jobs.json` now merge row by row (`tools/merge_state.py`, which every sync wires
    into git). Rows and notes from both sides are kept. Git stops only where both changed
    the same field of the same row two ways.

- **What a line-by-line audit of a real repo found, fixed.** Each was reproduced on real
  input first.
  - *Search:*
    - "<City>, ON, CA", the way Dayforce, SmartRecruiters and Workday write a Canadian
      location, was failed as "US on-site" ("CA" read as California). A country code beside
      a home region or city is now the country.
    - The home region written twice ("<Region>, <code>, <Country>") passes as home.
    - A list naming home and another country is flagged for the posting body to decide.
    - US-remote rows from a remote search are marked remote, so they are no longer failed
      as on-site.
  - *Old exclusions:* those citing a years bar, or only the name of the stage that wrote
    them, stopped blocking roles the current rules merely rank lower. A stated range or a
    required degree the person's own triage card knocks out still stands.
  - *Eligibility:* the gate now cuts "not open to work permit holders", "unable to sponsor
    a work visa", a requirement in a sentence that mentions "private equity", and a
    requirement to live in another country ("must be based in the US or Spain"). A list
    that includes your country passes.
  - *Reading postings:*
    - "asset" and "bonus" count as preference only as "is an asset" or "would be a bonus",
      so "required for our asset management team" is read as written.
    - A loan size or portfolio value is no longer read as the pay band.
    - "Long Name (LN)" joins "LN".
    - A preferred degree is never "do not apply".
  - *Employers and relisted roles:*
    - An employer where you are mid-interview keeps holding off new roles there, however
      long the process runs.
    - A role already applied to does not come back once its application closes.
    - Greenhouse rows are dated by first publication, not last edit, and Lever rows now
      carry a date.
    - A live contact softens the gap penalty in a round, as documented.
    - On a slow board, the named-employer searches run before the outlying places.
  - *Documents:*
    - One refused outreach note no longer stops the batch or leaves a half-written file;
      its `outreach.md` says it is not ready.
    - "8+ years" and "9 per cent" are checked against the profile.
    - A draft with no posting text says so instead of rendering untailored, and a kept
      draft renders through the same loader everywhere.
    - The deadline reaches the tracker.
    - The spelling check catches "-ises", "-isations" and plural American forms.
    - A rejected draft is never rendered.
    - A third letter paragraph the template cannot place is refused rather than silently
      dropped.
    - A letter that already fits the page keeps its opening paragraph whole.
    - The bullet split no longer swings on a fraction of a point, and filenames no longer
      end on "of".
  - *Networking and learning:*
    - "No action unless they reply" now does what it says.
    - A thread closed after the last reply (a dated close in `outcome`) is not reported as
      reopened.
    - A catch-up message is not counted as a connection request.
    - A hiring manager whose snippet says "recruiting" is not a recruiter, and plain job
      asks ("I'd love to apply", "consider me") are caught in a first note.
    - An interview stays an interview after a later rejection, a draft is credited only to
      its own role, and `/outcome`'s audit line reports the row it recorded.

- **Networking: nothing it suggests sending is something that cannot be sent.** From an
  audit of a real contact book:
  - A connection request nobody has accepted is no longer listed as a nudge: there is
    nowhere to write. After 21 days it is listed as one to withdraw.
  - Someone who accepted a request that carried no note is owed a first message, not a
    nudge on a note that was never sent.
  - A call or meeting in the log is not a message. A held one counts as a conversation, so
    the thread no longer "goes silent" the day after you spoke.
  - A nudge opening on a one-word name keeps its capital ("Hi Robin, Larkspur opened...",
    not "larkspur"). The check knows your employers, skills and every company in your
    contact book and tracker, and `validate()` flags a name it lowercased.
  - `validate()` refuses check-ins ("just checking in", "bumping this", "did you get a
    chance"). "Any update on the timing?" in a reply is still fine.
  - Tier 1 means a hiring post about your own work. "Our marketing team is hiring a
    content writer" from a data director no longer counts.
  - The question at the end of a first note is optional. A true line and a plain ask for
    a conversation make a complete note; a question made up to fill the slot is what
    read as artificial. A test of your own that requires the question needs updating to
    match.
  - Saving the contact book or the message log keeps the file's own line endings. A file
    saved from a spreadsheet used to be rewritten in full on every save, which is how
    two chats each logging a message collided on every line.
  - Greetings: "J. Smith" is "Hi J. Smith," and "Dr Smith" is "Hi Dr Smith,". A
    credential is never read as a first name.
  - A close you chose, written "closed on purpose: <reason>", is no longer reported as
    reopened on every run. A close without those words that is followed by a reply still
    is, because that catches a chat that closed someone by mistake.
  - `tools/network/state.py` lists employer names that are probably one employer and do
    not join ("Fernhill" and "Fernhill Freight"), never merging them, so you can add the pair
    to `COMPANY_ALIASES`.
  - `tone.DATA_DRIVEN_RULES` names the rules that fire only on your own data, so a test
    of your own that gives every rule a case can leave them out.

- **"Draft 1 and 3" works after every round, and in a later session too.** Each round's
  clean-up deleted the shortlist file drafting is staged from, so picking from a shortlist
  that had just been sent failed. The round now keeps it (the top 60, in the gitignored round
  folder), and in a later session, when that folder is gone, staging reads the committed
  `documents/rounds/<round>.json` and fetches each pick's posting from its board.
- **A single /apply now goes through the same pipeline as a batch.** It wrote the resume and
  letter by hand, so it skipped the bullet allocator, the layout the renderer enforces,
  `verify_batch.sh` and the kept `draft.json` (which is also what lets a result teach the
  next draft). It now stages the one posting (`tools/stage_picks.py single`), drafts with the
  same research, draft and grounding-audit stages, renders with `fit_to_page.py` and records
  the row with `record_drafts.py`. Its plan also asks whether you have already applied. Hand
  drafting remains only for a custom template from /add-template.
- **One folder per application.** The commands looked for `<company>_<role>/` while the
  tools wrote `<company>_<role>_<abbr>/`, so /outcome and /interview could start a second
  folder beside the real one. Every command now asks `tools/outreach.py --folder`, which
  finds the folder already on disk under either name.
- **The drafting workflow works in your repo, wherever it sits.** It sent every agent to a
  fixed path that only existed in the app's own container.
- `tools/fleet.py` counted only squash-merged pull requests, so a repo that merges the usual
  way was told nothing had come through a pull request.
- `/reset` now removes everything that is yours: each contact's folder under
  `documents/network/`, `documents/others/`, your own job boards, `networking/`,
  `gmail_sync/`, and the Notion sync record.
- The end-of-session commit now includes `profile/` (what you have taught it, and facts
  written back) and `company_research/`.
- No em dashes left in the skill documents, including the report /upskill writes, and two
  examples left over from the original project's own search are replaced with invented ones.

### Added

- **It learns what works from your results, with nobody having to say so.** Which messages
  drew a reply and which applications reached an interview were already on record, and
  nothing read them back. `tools/what_works.py` now does, by counting: no model call, and no
  file of its own to fall out of step. Before a message is drafted, it shows the ones that
  got answers, closest first, and drafting matches their shape (length, opening move, the
  question asked), never their words. Before /apply drafts, it shows the applications that
  reached an interview, with the summary and bullets their resume used, and those bullets get
  a small, capped lift in the allocator so the next resume for a similar role leans the same
  way. When a result arrives (/outcome, or /reply logging their reply) a one-line audit says
  what that result had and what the rate is now. A difference (alumni against cold, short
  against long) is reported only when both groups are big enough and the gap is unlikely to be
  chance; until then you see the examples alone. Messages are now logged with their full
  text, because one logged without it can never become an example. No profile upgrade: it
  reads what is already there.
- **It learns you, and keeps what it learns.** The defaults (the voice of a first note, the
  interview questions, who is worth contacting, how roles rank) are still where you start.
  Now every reaction you give outranks them and is kept for good in `profile/learned.json`
  (`tools/learned.py`). That covers "too formal", "not this kind of company", "stop
  suggesting recruiters", or an edit you make to a draft. Each reaction is applied at once,
  written into the setting it governs, and read before anything is drafted. Phrases you
  never want are flagged in every message and document. After drafts, messages, shortlists
  and questions, you are asked in one line whether you'd like anything different. No sync
  touches `learned.json`, and no upgrade changes a setting it records. When the app
  improves something you have shaped, you are offered the new way once (keep yours, or
  switch), never switched over. The greeting and the referral-ask wording are now settings
  (`GREETING`, `REFERRAL_LINE`, `REFERRAL_CLOSE` in `networking.py`), defaulting to today's
  words. Profile upgrade: learned-choices.
- **Every output is shown in the reply.** Messages, drafts, notes, interview packs and prep
  documents are pasted ready to use, and resumes and letters are sent into the
  conversation as files. A path in the repo is the record, never the answer.
- **Every improvement to the app reaches what you already have, by itself.** A sync always
  brought the app's new code, but not what the old code had already made: the profile your
  `/setup` wrote, the job boards it built, your call-prep documents, drafts not yet sent,
  postings ruled out under older rules. Those stayed as they were, and nothing told you the
  app now did them better. Every part of the app that leaves something in your repo is now
  versioned, and your repo records which version made what it has
  (`profile/build_versions.json`). When a part gets better in a way worth redoing, it is
  redone with no one asking: `/upgrade` in the background for a part of setup, the boards,
  drafts, interview packs, research, contacts or upskilling plans; the sync itself for
  prep documents; every round for postings ruled out by an older screen. A profile with no
  record is dated from when it was made, so one set up on the first release redoes every
  part of setup improved since, starting with your job boards. A redo adds and corrects but
  never removes: a value it would change goes beside yours as a question. Anything that
  needs your consent (your scheduled tasks) is asked, a few at a time. Changing how any part
  is done, or adding any file to the app, now fails the app's CI until that decision is made.
  No profile upgrade: this is what lists them.
- **Profile upgrades apply themselves.** Listing what a profile was missing and waiting for a
  yes meant nothing happened: nobody knows which of nineteen upgrades matter, so nobody asked.
  Now, when the sync lists any, Claude starts `/upgrade` in a background agent and gets on with
  what you asked; it researches and builds your job boards, writes the settings your field needs
  and the rest, from your profile, one commit each. At the end of its reply it tells you what
  changed and how to undo each (`git revert`). Only what needs you is asked, at most three
  questions at the end of a session: whether to read your LinkedIn job alerts, and every fact
  in your profile still marked `[CONFIRM: ...]`, which is now asked until it is answered instead
  of waiting for someone to run `/setup` again. The twice-weekly shortlist takes the app's
  updates and applies the upgrades before its round, so a board it builds is searched that
  round. The morning brief is unchanged.
  No profile upgrade: this is what applies them.
- **Profile upgrades: what the app added since you set up, and what it needs from you.** `/setup`
  runs once, so a part of the app that needs something on your side (your job boards researched,
  a setting with no safe default, a portal rebuilt) never reached a profile written before it.
  `tools/profile_upgrades.py` checks your repo for each one, and every sync now ends by listing
  what is pending, with what runs it and how long it takes; the twice-weekly shortlist carries
  the same line. **If you set up before 15 October 2026,** your next sync lists the upgrades
  waiting for you. This sync is the old copy of the sync and cannot, so the session runs
  `python3 tools/profile_upgrades.py` once to see them now. Nothing runs without a yes
  (superseded: upgrades Claude can do alone now apply themselves; see the later entry).
  No profile upgrade: this is what lists them.
- **Your LinkedIn job alerts can feed every round.** LinkedIn's alert emails are its own match
  for you, and they carry roles a keyword search ranks out of reach. Set `JOB_ALERT_QUERY` in
  `profile/search.py` (off unless you set it, because it reads your inbox) and the job round
  searches Gmail for those emails only, `tools/job_alerts.py` takes the job ids from them and
  fills each posting from LinkedIn's own page, and `run_round.py --alerts` screens and scores
  them with everything else. Built and tested on invented alert emails; the LinkedIn fetch was
  checked live. If your first real alerts yield nothing, say so: the id pattern is the one
  thing a real email could prove wrong.
  Profile upgrade: `job-alerts`.
- **Every round searches the job boards built for you.** A portal made by `/add-portal` for
  your country, field or level used to run only when you typed `/scrape`; `tools/scrape_wide.py`
  called LinkedIn and freehire by name and nothing else. Now any portal that is on and follows
  the portal contract is searched, health-checked and hydrated in every round, scheduled ones
  included, each kept to the `crawl-delay` its `SKILL.md` declares (one request a second when
  it declares none), on its own thread so LinkedIn and freehire send exactly the requests they
  did. A portal is called only when its `SKILL.md` says `contract: 1` (`/add-portal` writes it
  once the CLI takes the round's flags). A board that fails three requests in a row, or runs
  past 20 minutes, is stopped and the round goes on; its detail fetches get 15. `PORTAL_LOCATIONS`
  in `profile/search.py` gives a board its places as it writes them.
- **`/setup` researches and builds your boards.** It finds the boards that serve your country,
  city, field and level, checks each one's robots.txt, builds the best one or two with
  `/add-portal`, and records every board it looked at, built or not, with its source, in
  `profile/search.py` `PORTAL_RESEARCH`. `python3 tools/portals.py` lists the ones with no
  portal, and a round that misses its yield target names them.
- **`START_HERE.md`**, the five steps from this page to a working search, in plain words:
  make a private copy with "Use this template", let Claude see it, set up the cloud
  environment (the setup line and the job-board domains), say "set me up", and use it.
  Linked from the top of the README.

### Changed

- **The app ships no country's job boards.** The four Danish portals (`jobindex-search`,
  `jobnet-search`, `jobdanmark-search`, `jobbank-search`) are deleted: the app is for anyone,
  anywhere, and a board for one market belongs to the people in it. The app keeps
  `linkedin-search` and `freehire-search`, which work in any country. Every other folder in
  `.agents/skills/` is now yours (`tools/personal_paths.py`): a sync never touches it or calls
  it drift, and the app's leak scan fails if one reaches the app. **If you search Denmark and
  had one of the four on,** this sync deletes it. Build it again with `/add-portal`, which makes
  it a portal every round searches. Putting the old one back (`git checkout <this sync's
  commit>^1 -- .agents/skills/<name>`) gives one `/scrape` can run by hand only: it predates
  the portal contract, so rounds skip it.
  had one of the four on,** this sync deletes it; put it back as your own with
  `git checkout <this sync's commit>^1 -- .agents/skills/<name>` and commit, or build it
  fresh with `/add-portal`.
  Profile upgrade: `missing-portal`.
- **The screen's job-family flags and two networking reasons are your profile's.**
  `tools/score_posting.py`'s wrong-family and homonym flags ("reporting and dashboard building
  is the whole job", "'modelling' here is valuation") were an analyst's, and the networking
  revenue-role reason said "dressed as technical" to everybody. They are now `SCREEN_WRONG_FAMILY`
  and `SCREEN_HOMONYMS` in `search.py` and `NOT_HIRING_REASON` in `networking.py`, with neutral
  defaults; `SPAM_BULK_ROLES` in `networking.py` can take your own job off the staffing-spam
  list. **If you are an analyst and want the old flags**, copy the example's
  `SCREEN_WRONG_FAMILY`, `SCREEN_HOMONYMS` (`profile.example/search.py`) and
  `NOT_HIRING_REASON` (`profile.example/networking.py`) into your profile.
  Profile upgrade: `screen-flags`.
- **`person.json`'s keys are listed with everything else.** `python3 tools/profile_names.py
  person` shows every key a tool reads, whether it is needed or optional, whether the example
  sets it, and where it is read.
- **The evaluation template is written for any work status.** `04-job-evaluation.md` assumed a
  permit holder; a citizen now writes one line, and a free-movement row covers EU/EEA and
  Swiss, Common Travel Area and Trans-Tasman citizens. **If your profile is a citizen's and
  was written from the old template**, nothing breaks; `/setup --section market` rewrites it.
  No profile upgrade: nothing breaks, and the rewrite only tidies a citizen's eligibility gate.
- **Scheduled briefings have two set-ups that work, written out step by step.**
  `automation/README.md` now walks through **(a)** one chat per task ("Job search: morning
  brief", and "Job search: shortlist" for the twice-weekly round, whose key and prompt file
  stay `job_round`), created with your private repo and each task bound to its own chat,
  whose reply is the briefing; or **(b)** each task made in the
  Claude app's Routines screen with the repo ticked and notifications on, for a push. It
  gives the exact prompt each task stores (`python3 tools/routines.py stub <key>` prints
  yours) and how to test without `fire_trigger`. `_common.md` makes the final reply the
  message and depends on no relay. **If your registry has an `ops_session` and a relay**,
  nothing changes for you: that older set-up is still recognised and still relays, and
  the README says why never to rebuild that chat (a chat made now is refused the hand-off).
  `python3 tools/routines.py check` validates `profile/routines.json` (prompt files exist,
  ids well formed and unique, every cron carries `CRON_TZ`), and `ci_local.sh` runs it.
  A long-lived scheduled chat is capped with `CLAUDE_CODE_AUTO_COMPACT_WINDOW=200000` on a
  cloud environment only those chats use; the app's `.claude/settings.json` is synced to
  everyone, so a per-model cap there would squeeze every chat on that model.
  No profile upgrade: scheduled briefings are optional, set up from `automation/README.md`.
- **A profile without employer tiers can meet the yield target.** `tools/fit.py` divided
  opportunity by a fixed 130 before multiplying it into priority, a number calibrated on a
  profile with tiers, leverage and core capabilities. Without them opportunity tops out at
  58, so no posting ranked above about 45 and every round reported MISSED after three
  expansions. The divisor is now 130 or the most your profile can score, whichever is lower
  (`opportunity.SCALE`; `OPP_SCALE` in `search.py` pins it). **A profile that can score 130
  ranks exactly as before**; one that cannot sees every priority rise in proportion, in the
  same order.
- **Networking looks for your colleagues, not a data team's.** `/network` searched every
  employer for data scientists, counted only data titles as "in function" (so a nurse's run
  would write every employer off as having no relevant presence), and read "I'm in
  marketing" in a reply as a mismatch for everybody. `profile/networking.py` now holds
  `TITLE_SETS`, `FUNCTION_TITLE`, `HANDS_ON_TITLE`, `HIRING_ROLE_NOUNS`,
  `HIRING_HEADLINE_NOUNS`, `OTHER_FUNCTIONS`, `OTHER_FUNCTIONS_MOVED`, `OWN_FUNCTION_WORDS`
  and optionally `NOT_HIRING_TITLES` (`None` for someone in sales).
  **After this sync, add them to your `networking.py`**: `/network` refuses to search
  without `TITLE_SETS`, and without `FUNCTION_TITLE` every in-market manager counts as in
  your function. `profile.example/networking.py` shows the shape (a data team's values).

Found by a sweep of the whole app for anything that assumed a data analyst a few years in,
in North America. **Nothing to do unless a default below is wrong for you**; each is a
setting now, and `python3 tools/profile_names.py` lists every one.

- **Experience thresholds are measured from your own `YEARS_HELD`.** They were fixed at 7, 9,
  11 and 13 years in `tools/fit.py` (6, 8 and 10 in `tools/opportunity.py`, and the screens'
  flags likewise), which is right for someone with four years: twenty years' experience lost
  points on "10+ years", and a new graduate lost nothing on "6+". If your scores move after
  this sync, this is why, and it is the fix.
  No profile upgrade: every profile already sets `YEARS_HELD`.
- **`/interview` uses your own STAR examples** (`profile/07-interview-prep.md`). It read the
  app's guide, whose examples belong to the fictional example person. And `/apply` drafts your
  summary from the profile statement templates in your `profile/CLAUDE.md`, never from the
  example person's in `05-cv-templates.md`. If your `profile/CLAUDE.md` has none, add 2-3.
  Profile upgrade: `interview-prep`.
- **Your resume's page count and section order** are `documents.resume_pages` (default 1)
  and `documents.section_order` (default summary, experience, skills, education,
  certifications) in `person.json`; `fit_to_page.py` and `verify_batch.sh` follow them. A
  recent graduate can lead with education; a long career can take two pages.
- **The letter's "Dear" and "Page"** are `documents.salutation_prefix` and
  `documents.page_label`, for a letter in another language.
- **Your weekend** (`search.py` `WEEKEND`, default Saturday and Sunday) sets every
  business-day follow-up date. **Contract work** is docked 6 unless `OPP_CONTRACT = None`.
  `MANAGES_PEOPLE = True` stops the screen flagging roles with direct reports. The portal
  health probe's word is `CANARY_QUERY` (default "data").
  Profile upgrade: `market-week`.

Found by the first person set up outside data analysis. **If your profile was written before
this, three things to do after this sync**, all in `profile/`:

- **Your resume's Skills headings are yours now, and a resume will not render without them.**
  They were hard-coded as a data analyst's ("Languages and modelling", "Data engineering and
  cloud", "BI, tooling and delivery") and printed on everybody's resume. Set `LABELS` in
  `skills.py`: one `(line, heading)` per line, in your own words; `MERGE` and `MAX_PER_LINE`
  are optional (`profile.example/skills.py` shows the shape). Rendering stops with
  `NoHeadings` until you do.
- **No title is docked for its level unless your profile says so.** `tools/fit.py` docked
  every junior, graduate, intern or trainee title 25 points, and `tools/opportunity.py` docked
  those 25 and director, head-of and principal titles 12, for everybody. They now read
  `FIT_BELOW_LEVEL`, `OPP_BELOW_LEVEL` and `OPP_ABOVE_LEVEL` from `search.py`. If you are
  mid-career and want the old behaviour, copy the three patterns from
  `profile.example/search.py`. **If you cancelled the junior penalty in your profile** (a
  bonus for junior titles, say), take the cancellation out, or junior roles now score high
  twice over.
  Profile upgrade: `level`.
- **Your bullets' themes can be your own.** `tools/allocate.py` matched postings only against
  a data analyst's theme words, so a theme outside them scored nothing and bullets were picked
  on weight alone. Add `THEME_CUES` (theme -> the words postings use for it) to `bullets.py`;
  `python3 tools/allocate.py` names every theme no cue matches.

- **Every portal has a switch that works, and it is the person's.** The `enabled:` flag in
  a portal's `SKILL.md` used to switch off nothing a round did, because
  `tools/scrape_wide.py` called LinkedIn and freehire by name. It, `tools/hydrate.py` and
  `/scrape` now ask **`tools/portals.py`**: the `SKILL.md` default, then the person's
  `PORTALS` in `profile/search.py` (`{"linkedin-search": False}` turns LinkedIn off). A
  portal that is off is sent no search, probe or detail request. **`linkedin-search` and
  `freehire-search` are on by default**; `/setup` tells the person that LinkedIn's
  robots.txt disallows the guest endpoints the search uses, and the choice is theirs.
  `python3 tools/portals.py` prints what the next round searches and why.
- **A4 or US Letter follows the country.** `person.paper()` prints on US Letter across most
  of the Americas and A4 everywhere else, from `identity.country` in `person.json` (or
  `search.py` `PORTAL_COUNTRY`). `documents.paper` and `documents.letter_paper` still win
  where set, so **if your profile sets them only because the app once needed it, remove
  them** and let the country decide.
  Profile upgrade: `country`.
- **The guides no longer steer towards data work.** The networking skill and discovery
  playbook, the writing style's role-type language, `/expand`'s competency taxonomy and the
  upskill skill use field-neutral wording, with examples from several fields.
- **`/setup` writes `profile/` and nothing else.** It refuses the app itself and any public
  repo before a word is written, asks the person only plain questions about themselves,
  researches their market (boards, employer ATS, eligibility wording, pay, document
  conventions, place names) and writes every profile file in the shape of
  `profile.example/`, plus empty state files. It used to edit the app's own skill files,
  CLAUDE.md and the example CV, which the next sync would undo.
- **`/reset` has a `state` scope** and removes `profile/` whole rather than blanking files.
  It never deletes the app's templates and fonts.
- SECURITY.md, SETUP.md and the README describe the app as public and a person's copy as
  private.

### Fixed

- **Regressions from the networking rework, caught by a person's own profile tests.**
  - A first note or InMail with no opener read "Hi Robin, Saw the post": the clause after the
    greeting comma is lowercase again.
  - "Hiring in <City>, <Other City> or remote" read "remote" first and lost tier 1; the named
    city is read first.
  - "After 6 years at <Employer>, on to the next thing." is a departure again; the list of
    leaving phrases is wider.
  - "We are not hiring on my team right now." is a no again ("my team" had excused it), so
    the stop-after-two-nos rule fires. A no is excused only by an offer to talk, a booking
    link or an address to write to.
  - "<City>, ON", the ordinary Canadian form, read as another country and ranked the person
    last. A location is abroad now only when it names a country the profile lists as not
    home, so postal abbreviations need no place in `REGION_WORDS`; a short word there ("on",
    "in") is no longer matched as a word in posts. Remove any abbreviation added to
    `REGION_WORDS` as a stopgap.
  - Triage's working fields can no longer become columns in `network_contacts.csv`; columns
    added by hand in the file are still kept.
  - `/network` shows each person with their message, ready to paste, in the same reply.
- **Postings blocked for good by a skip that was never a verdict, and internal postings
  surfaced.** `seen_jobs.json` skips the throttle derives afresh every run blocked their
  postings permanently: a referral hold kept 59 postings at one employer out for a month
  after the referral had converted, and a do-not-target entry's skips outlived its review
  date. A referral hold, do-not-target, the company throttle, a same-employer duplicate
  and the candidate's bar no longer block from the record (the live hold is applied at the
  prefilter instead, so they still cost no fetch while it lasts), and neither do older
  rounds' queue decisions ("not scored this round", "never read by a model"); an
  `excluded` entry citing any of them is treated the same. A posting on a Workday
  internal site (`/Privileged/`), which an outside applicant cannot use, is dropped at the
  prefilter with the reason `eligibility: internal Workday site`; a profile can name its
  employers' other internal sites in `search.py` `WORKDAY_INTERNAL_SITES`. No profile
  upgrade: both take effect on the next round.
- **Finding people: the same person twice, the wrong people as tier 1, employers written off
  on nothing.**
  - "Already contacted" matched on names alone. A name in another script reduced to
    nothing and matched the first person at that employer; "Søren Møller" and "Łukasz"
    lost letters; the profile URL every result carries was never compared. It now
    matches on the URL first, keeps every script's letters, and folds ø, ł, ß and the rest.
    Employers key alike written with "&" or "and", with accents or without.
  - Tier 1 is a live hiring post about your own work: another job seeker's "I'm looking
    for my next opportunity", a marketing director's "we're hiring", a remote role in
    another country and an undated headline no longer count. Post permalinks, where those
    posts live, are kept with their exact date instead of being filtered out.
  - A result with no location is kept as unverified, not read as somebody elsewhere; an
    empty search records nothing; "no relevant presence" holds for 90 days, not for ever.
  - Places match on whole words: Aylesbury is not Bury, Manchester, New Hampshire is not
    Manchester, and a home city of two words gets its metro.
  - A hiring post with a few emoji and an in-house recruiter are no longer dropped as
    spam, and "after 8 years at Acme I lead data" is tenure, not a departure.
  - Searches use the employer's everyday name, alumni are searched once per run, drafts
    are kept in `documents/network/<id>/draft.md`, and LinkedIn's connections export in
    `documents/linkedin/Connections.csv`, if you add it, puts the people you already know
    first. No profile upgrade: the new title settings default to the English ones.
- **Networking messages you could not send, and replies read the wrong way round.**
  - Connection notes were capped at 300 characters and InMail drafted for everyone, which is
    a Premium account's limits: a free account (a 200-character note, a handful of
    personalised notes a month, no InMail except to an Open Profile) was handed drafts it
    could not send. The limits now follow your LinkedIn plan (`profile/networking.py`
    `LINKEDIN_PLAN`), the free ones until you say, and the weekly budget counts drafts
    already queued. Profile upgrade: linkedin-plan.
  - An InMail had no subject line and none of the first note's rules. It now has a
    subject of a few words naming the common ground (never "Quick question" or a job),
    the first note's shape and one paragraph of evidence.
  - "Not interested, thanks." and "Please stop messaging me." read as friendly short
    replies and drew a call invitation; "not hiring, but happy to chat" read as a no, so
    two of them closed a booked call. Both now read right, "talk to <a colleague>" reads as
    a referral, and a thread at `call_booked` or `referral_in_progress` is never stopped.
  - An empty `/reply` on a thread we had already answered re-read their old message and
    drafted a CV already sent; it is now a quiet thread, and `/reply` drafts no second
    nudge.
  - "Do you have any openings on your team?", "could you refer me" and five other plain
    job asks passed the first-note check; a note whose common ground is their hiring
    drops the "looking for my next role" clause; a question ends in a question mark.
  - The per-application outreach note is checked by the same tone rules, says its
    character count, comes with a version that fits a connection request, and no longer
    tells you to ask someone who never replied for a referral. `/apply` now checks who is
    already talking to the employer before drafting, and writes the note.
- **A job board built for you searched your home city and nothing else.** A round sent a
  person's own board one place, the first in `SCRAPE_LOCATIONS`, unless someone had listed
  its places by hand, so the towns around it, the region and the country went unsearched
  while LinkedIn searched all of them; and it never asked any board for remote roles. Every
  board now searches every place in `SCRAPE_LOCATIONS`, home deep and the rest two pages, and
  remote roles where it can filter for them (`remote: true`, `--remote`). `/add-portal` builds
  CLIs that read places as LinkedIn writes them, cover a commute's radius around each, and
  take `--remote`; `/setup` writes the whole metro area and the country as places, and the
  wider regions an employer abroad files remote roles under. Boards you already have are
  rebuilt this way in the background (boards version 3), and your places widened (market
  version 3). No profile upgrade: build_versions carries it.
- **A portal that went quiet is reported again.** `run_round.py` read the health probe's file
  after pruning had deleted it, so a portal returning nothing was never named and a MISSED
  round blamed the market. It is read first now, and a DOWN portal is named on every round,
  met or missed.
- **`ci_local.sh` is green again in a person's repo.** The check that no real scheduled-task or
  chat id is committed to the app read every tracked file, so after a sync it failed on
  `profile/routines.json` and `handoff/`, the person's own files and exactly where their ids
  belong. It now skips what `tools/personal_paths.py` calls personal.
- **A vacancy open only to the employer's own staff is cut.** A test of the scheduled
  shortlist ranked an "Internal Mobility" posting eighth; nothing screened for it. A title
  saying "internal mobility", "internal only" or "internal applicants only", or a sentence
  restricting the role to current or existing staff, is now a cut with the quote. "Internal
  candidates will be prioritised" and "Internal Audit" are not. Postings in another language
  use `INTERNAL_ONLY_TITLE` and `INTERNAL_ONLY` in `search.py`.
- **The shortlist message reads well on a phone.** One role per block (role, employer and
  score first, location, posting date and one reason on the next line, the link on its own
  line), warm-route notes under their role, and a failure line only when a step failed.

- **A junior role no longer scores mentoring bullets up.** `tools/allocate.py` counted the
  bare word "junior" as a mentoring cue, so every posting for a junior role pulled your
  mentoring bullets forward. It now counts "junior" only as the object of the work
  ("develop junior", "train junior", "support junior"), plus "upskill".
- **`/setup`'s environment check is `python3 tools/env_check.py`.** The old inline check read
  any HTTP status as success, so a host your network policy refused still "answered", and it
  never looked at Ashby, Workday, pypdf or bun. It now names a policy refusal as one, catches
  a pypdf that is installed but panics (the `cffi` case), checks bun, and probes LinkedIn,
  freehire, Greenhouse, Lever, Ashby and your first Workday board.

- **Messages say your word for the document.** The email composer wrote "My resume is
  attached", the referral ask "Happy to send my resume", one outreach-note close "does not
  fit on a resume", and the reply guidance "Do not attach a file named CV; the attachment
  says resume", whatever `person.json` `documents.noun` said. All of them now use your noun,
  the guidance names your banned word, and `tone.check` reports any word in
  `documents.banned_nouns` in a message (`document_noun`; "CV" keeps its old rule), so
  "my resume" no longer passes in a CV market. "Resume" as a verb is not flagged.

- **A credential stated as "essential", "mandatory" or "must be registered" is a credential
  gate.** "A recognised accounting qualification (ACA, ACCA or CIMA) is essential" passed,
  so a full application could be drafted for a job you cannot hold. The sentence must still
  name one of your profile's `DESIGNATION` credentials, and "desirable" still wins.
- **A short posting is still read for its bars.** A body under 400 characters skipped every
  gate; "Active SC clearance required" or "Fluency in Welsh is essential" in a snippet went
  through. Every gate now reads what there is, and the row is still marked `thin`.
- **Pay is read however the posting writes it.** "EUR 35,000", "45 000 €", "GBP 45,000 to
  52,000", "€45-55k", "£45k-50k pa" and "₹12,50,000" (and lakh, crore and LPA) were read as
  no salary stated, so a range under your floor was never flagged and a high one never
  earned its points. The market's symbol or `CURRENCY_CODE` may sit before or after the
  figure, a range's bare end takes the other end's currency, and "per annum", "p.a.",
  "DOE", "package" and "CTC" are pay cues. A single figure counts only right after a pay
  label ("Salary: €38,000"; "up to" is a top, "from" is a minimum and is not scored as one).
  `tools/opportunity.py` now reads the screen's range rather than its own pattern, so the two
  cannot disagree. **Scores move after this sync** where postings state pay in a form the
  old pattern missed (a "k" figure, a code, a space separator); that is the fix.

- **`verify_batch.sh` no longer fails letters written the way the style guide asks.**
  `audit_letters.py` required the opening to name the role, which pushed every letter back
  to the "I am applying for the <role> role" opener `03-writing-style.md` bans; it now flags
  that opener instead, and asks for the role only when the batch holds two roles at one
  employer. The opening must still name one of your employers, but as people write it: "at
  Brindle & Hart" names Brindle & Hart Logistics. **If you call an employer something
  `roles.py` does not hold** ("Oakmere" for Oakmere Foods), add `known_as="Oakmere"` to that
  role; the outreach note's hook uses the same matcher.
  No profile upgrade: the audit names the employer when a short name needs `known_as`.
- **A date running into a capitalised word is no longer a claim.** `check_numbers.py` read
  "2024 Weekend" as "2024 week" (and "12 monthly", "3 hourly", "2023 Daytime" likewise), an
  ungrounded number that failed the batch.
- **Ireland's DAC, CLG, UC and Teoranta, Canada's ULC, and "Pvt Ltd", "Pte Ltd", "Pty Ltd" and
  "Co., Ltd."** come off the salutation, the outreach note, the document file name and the
  company key, so the throttle sees "Acme DAC" and "Acme" as one employer. "Acme Pty Ltd"
  used to become "Acme Pty". A draft re-rendered after this sync for an employer with one of
  these forms is written under the shorter name.
- **A draft's file name is settled before it is rendered.** `fit_to_page.py` read a
  hand-written `abbr` ("FF") before the renderer replaced it with the derived one, so the
  last compile looked for a file never written; a draft with no `abbr` was a bare
  `KeyError` there, in `outreach.py` and in `record_drafts.py`. A shortlist row with none
  now says so and names the employer.
- **The leak scan no longer treats a placeholder as a person.** An employer entry such as
  "Projects", "Freelance" or "Career break" became a denylist entry, matched the app's own
  headings, and forced a rename on the person's resume. Placeholders are skipped; a real
  employer with such a word in its name ("Acme Projects") is still an entry.
- `/setup` checks for LaTeX and the job-board hosts first, and gives the environment settings
  then, so they can be changed before the session that needs them rather than after.
- The prefilter's title reason no longer says "analytics, data, modelling, risk or pricing";
  it names the profile's `POSITIVE` list.
- `tools/build_app.py` no longer writes a phone number out as an example: the one it had was
  a test person's own, and their leak scan failed on the app's file.

Found by the first end-to-end setup of a fictional person in a new market, from a fresh
template copy:

- **The leak scan failed for anyone without a North American phone number.** A non-North
  American number now yields its national grouping (with and without the trunk 0) instead of
  a three-digit slice that matched everywhere, and the reserved `example.*` domains the app's
  templates use are never entries (`build_app.phone_forms()`).
- **An app test read the person's own tracker**, and failed after a new repo's first `/apply`.
  It reads the example person's temporary state, as every app test does.
- **Scoring crashed on a profile shaped like the example.** The example's `FIT_MISSING` held
  pairs where `tools/fit.py` reads triples; a new test scores a posting against the example.
- **`tools/profile_names.py`** lists every name the tools read from a profile, whether a tool
  needs it, whether the example sets it, and where it is read; `/setup` uses it, and a test
  checks the example sets every name a tool cannot do without.
- `/setup` writes `seen_jobs.json` as `{"seen": {}}` (the tools read that key), commits before
  the checks that read the commit, states the role-heading shape, and says a Workday board
  cannot be guessed.
- The commit recipe in CLAUDE.md adds one existing path at a time: one `git add` with a path a
  new repo does not have yet staged nothing at all.
- The cover letter is printed on the profile's paper (`documents.letter_paper`, defaulting to
  `documents.paper`), no longer always US Letter.
- "Pty" is a company suffix; the duplicated-word check no longer fires on a phone number's
  repeated digit groups; the example's role headings use the shape the prep tools read;
  `/apply`'s rule on gaps now matches rule 8 of the writing style.

## [3.0.0] - 2026-10-14

The first release as a template: one app, any number of people, each in their own private repo.

### Added

- **Everything about a person lives in `profile/`.** Identity, history, bullets, skills, market,
  preferences and voice, read by every tool through `tools/person.py`. No tool names a person, an
  employer, a city or a currency of its own; a repo with no `profile/` starts with `/setup`.
- **`tools/personal_paths.py`, the one list of what belongs to a person**: the profile and the
  search's state (tracker, contact book, threads, documents, research). Everything else is the
  app's.
- **An example person, `profile.example/`.** Fictional, complete, and what the app's own tests run
  against, so the suite gives the same answer in the app and in a person's repo. A person's own
  tests live in `profile/tests/` and run in a separate process.
- **`tools/sync_app.py`.** A person's repo pulls the app's updates and never sends anything back.
  The first sync of a template-made repo merges unrelated histories; an app-owned file edited in a
  person's repo is put back and named; personal paths are never touched; `--check` reports how far
  behind and any drift.
- **`tools/build_app.py` and `tools/leak_scan.py`.** The app is built from a person's repo by
  removing every personal path, then scanned for anything of theirs that is left: contact details
  by shape, and every name and fact the person's own data holds, in every form it is written in.
  `tools/ci_local.sh` runs it on every check in a person's repo, and the app's CI runs it on every
  push.

### Changed

- **Private repos spend no Actions minutes by default.** Every CI job runs on a public repo or a
  manual dispatch; `./tools/ci_local.sh` runs the same checks locally, Python 3.10 leg included.
