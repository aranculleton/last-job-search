# The page's design language

For whoever changes the page (`templates/app/`): a chat or a person. Each rule says which
test holds it, so a change that breaks one fails before it ships. The person reading the
page is tired, often on a phone, and not technical: every screen answers "what do I do
next?" in its first lines, and nothing asks for a decision a default could make.

## Places

- Seven places: **Brief** (the home screen), **To do**, **Jobs** (To apply, Applied),
  **Contacts** (one list, each person with what to send them), **Coming up** and **Chat**
  together in the side menu, and **Settings** alone at its foot. Five sit in the phone's tab
  bar (Brief, To do, Jobs, Contacts, Coming up), and Chat is the header's button on a phone as
  on a computer: on a phone Coming up opened only through the Brief, and Progress lit the Brief
  with no way back (the redesign's second round, 2026-11-17). To do alone carries a badge, and
  no other tab a count; the Chat button a small grey dot after its word while an answer waits
  unseen. In the side menu Jobs, Contacts and Coming up carry a quiet count where they have one
  (to apply, to send, coming up), Contacts' the messages its summary says are to send: it had
  none while Jobs and Coming up had theirs (the screen review, 2026-11-18). (layout 6, nav
  order test; contacts rules test; menu count test)
- Each screen: its title, one plain summary line, at most three blocks before the first item.
  A way to somewhere else (the new jobs, Start again, Paste a message) is a soft pill beside
  the summary, centred on its line, never an underlined line under it; what Claude is doing is the header's work
  pill and each card's own line, never a line of the header. (layout 1 to 3, one-card tests)
- A long list opens on its first few and folds the rest one tap below ("Show 6 more"): To do
  five today, Drafts five, Contacts who has a message to send and who needs you. Never a
  filter left on. The fold's count is what it still holds: once tapped it goes, and its first
  card takes the focus; "Show 1 more" never stays over what it showed. (layout 2, crowd tests,
  fold test)
- To do's five are what is late or due today first, then the questions; setting-up cards wait
  behind the fold. What is not due yet ("Next 7 days", "Later") waits under one fold, "Not due
  yet (5)", shut until opened whatever today holds: its cards are not today's (open by itself,
  its chevron said shut over five cards, the UX review, 2026-11-17). With nothing due today To
  do says so as good news: a soft clay circle with a tick, "Nothing left today", one quiet line
  and one quiet "See what's coming up" (the Brief's Today the same when it has nothing). Every
  fold on To do is the one disclosure: its words in the ink at 14/600, a 16px chevron pointing
  right while shut and down once open, a finger's height on touch. (calm test) The small questions (a yes or a no, a choice of a few) are one card, "Answer 4 quick
  questions", always among the five: one question at a time in its grey box with "1 of 4", each
  answered with its own control (answerBox), the next there the moment it is answered. Its
  title says what to do: "4 quick answers" read as a count, after the Brief's "4" before it (the
  UX review of the redesign's second round, 2026-11-17).
  (tired-person tests, quick answers test)
- **One ranked list.** The Brief's Today is To do's first card and its Next the three after it,
  in To do's own order (`todoQueue`: its bands, then each band's employers, then kinds), each in
  its card's own words, Today with that card's own button, filled. Today says To do's own count
  over it ("1 of 4", the badge's number); Next's rows carry no number, their order says it, and
  a step not due yet says its day ("2  4 quick answers" read as a count, the UX review of the
  redesign's second round, 2026-11-17). The next interview goes to the top of
  both from as many days before as the person chose (Settings, "Your next interview on the
  Brief"). The one exception: something booked today and not over leads Today, an interview
  first, then a call, a test, a deadline, anything else, then by its time, as the maintainer
  set it (2026-11-02: "the most upcoming event"; "if there are multiple things today then the
  most important one like an interview or a call"); it has no count over it, being none of To
  do's cards, and Next is then To do's first three, an interview today that
  is To do's first card said once. With nothing on To do or booked today, Today is the first
  search. Coming up lists everything booked, the one Today leads with included: a week with
  two interviews showed one, and read as the other missing (the maintainer, 2026-11-18: "i defo
  have multiple things coming up but only one is showing in brief"). The one Today leads with
  is its day, time and title there and nothing more: its prep's button is Today's, and twice it
  made the Brief's first row the tallest and took the room the progress chart grows into. Why: the Brief's Today picked one thing, its
  Next three another and To do a third, and their counts read 4, 1 and 3 over seven messages
  (the redesign's reviews, 2026-11-16). (one-answer test; Today tests)
- What helps Claude do more (your profile, reading profiles, your LinkedIn messages) is never
  counted among today's things: it is one soft card right after them, above "Not due yet", in
  To do's own style, under its own small heading, "When you have a minute" (under "Needs your
  answer" it read as one more question, the screen review, 2026-11-11): its title "Help Claude
  do more", the first one's one plain line saying what it gives ("Your profile: every resume
  and letter is built from it"), and its one pill to start it, which puts that one's own card
  in its place; the rest fold under "N more ways to help Claude". The LinkedIn task is said one
  way wherever it is offered, "Add your LinkedIn messages" (To do's card and its pill, Contacts'
  foot, and Settings' row "Your LinkedIn messages"): three screens said "Bring in your LinkedIn
  messages", "Add your LinkedIn download" and "Your LinkedIn download", and "download" said
  neither of what nor to where (the redesign's second round, 2026-11-17).
  With nothing due today, its first card shows at once under its own heading. Why: at the foot
  of To do, among the folds, it was not found (the maintainer, 2026-11-07), and as one faint
  line after today's things it was "so hidden" (2026-11-10). (help test)
- One card an act and one card a person. A person is never on three cards: their follow-up,
  what they asked for and a job's "ask them before you apply" are one card for them, led by
  what they asked, the referral its grey box, its Done finishing all of it. A referral with no
  row about them, a closed posting, and a draft Claude is fixing are never To do cards: they
  are notes on their own cards (the job's, the draft's). A closed posting is set aside by
  itself, with Bring back under Set aside. (one-card tests)
- To do never offers a fix: a draft or a message that fails a check with a clear fix is fixed
  by Claude by itself, queued by the engine (`app_model.message_fix`, `tools/app.py`
  `self_fixes`), its own card saying so. One Claude tried and could not fix is said on To do
  with no button, its own card offering it again. Only a fact only the person knows is asked,
  as that work's one question. (one-card tests)
- An item's actions are defined once, for every card that shows it (`ivActs` for an
  interview, `canSayReplied` and `theyRepliedBtn` for a person): To do offers what Coming up
  and Contacts offer for the same item, with the same names ("Read your prep" everywhere).
  What someone asked for is one task in one sentence wherever it shows (To do, Jobs, Contacts,
  their card): "Send Tamsin your CV", with Get the CV for Tamsin, then I sent it, which does the
  same wherever it is pressed: the CV logged as sent to them with its file and their row about it
  done (`askWords`, `askBtn`, `askSent`; the redesign's second round, 2026-11-17: four screens
  said "Choose the role", "Made for Tamsin", "See the CV for Tamsin" and "Asked for your CV"). An
  interview's card: its next step and Add to calendar; Practise with Claude, Update my prep and
  a new day under More; they said no and I withdrew in its trash. Two days before and the day
  before, practice is on its face instead of the calendar: "Practise 3 questions" (its prep
  opened with the answers hidden, at the first likely question) beside Read your prep, with
  a line saying so ("Today: practise 3 questions, about 10 minutes"), or Practise with Claude
  where there is no live prep (the UX review, 2026-11-10, U-4). Coming up's row leads with the
  same step on those days (`ivPractiseDay`, one answer for every place). On those days Add to
  calendar waits under More after the three, then Something else, and nothing else is in it:
  when the prep was made is on the card's line of facts ("Prep ready, updated 29 min ago"),
  with the pencil that changes it beside it, and "Also at" is on the application's own page.
  Why: More opened eleven lines deep, the prep's time, "Also at", a tip about the pencil and
  "Edit the prep" among its buttons (the maintainer, 2026-11-11). (one-card tests, More test)
- To do holds only what there is to do. Someone who has not answered the person's limit of
  messages is never a card there, nor counted. In Contacts they wait below the fold with the
  others who need nothing, their row saying to leave it unless they write back, with Close.
  (contacts rules test)
- Every screen is the whole width, as the Brief is: its column fills the space between the
  side menu and Claude's work and narrows only as they take room (the menu's names shown, the
  work panel open) or the window does. No screen sits in a narrow column of its own; card text
  keeps its own measure. Settings and Your profile are the whole width too, their groups in two
  columns where the screen holds two of 400px and one under the other where it does not, so a
  value never sits far from its name (the redesign's second round, 2026-11-17: both were a
  720px column of their own; layout test: whole width). Contacts' cards stand side by side the
  same way where the list holds two of 620px (Contacts, below). The side menu opens on "Icons only", its own section above the
  screens under one rule, as Settings is below them. (layout and menu tests)
- Claude's work has one button on every screen, the pill in the header. On a wide screen it
  opens and closes the panel on the right, as the menu's "Icons only" folds, remembered on the
  device (open beside every screen but the Brief until the person chooses); narrower, it opens
  as a panel on the right, and on a phone as a sheet from the bottom. (pill tests)
- On a computer and on a phone the Chat button is the header's last control, a soft button
  with its icon and "Chat", never floating over the page: bottom right it covered a bin, a Copy button and a value
  in Settings (the redesign, 2026-11-16). Its panel opens under the header at the right, or the
  button sits beside the page's name and the panel at the left where the person chose it
  (Settings > Look, Chat panel, or the panel's own arrow; the same choice, kept on the device),
  small or big. While the panel is open on a computer the page keeps its width clear of it,
  and Escape anywhere on the page closes it, so nothing the keyboard reaches sits under it
  (WCAG 2.4.11, the accessibility review, 2026-11-17).
  The panel's controls are the page's own soft pills (Open in Chat, Close), never underlined words.
  The conversation opens on its last day; earlier messages come only by its Show, never by
  scrolling up (the maintainer, 2026-11-06). (chat panel tests) On a phone the Chat is as tall
  as the room under the header as it is drawn, so it opens with its first words in sight,
  never behind the header (taken as 56px, its first words slid under the Refresh pill,
  2026-11-11). (overlap test: chat opens)
  The box keeps to the foot from the first look, so the first message never moves it; with no
  messages its starters are soft buttons just above it, centred under a centred heading ("What
  can Claude do for you?") and a short intro in the room above them, and there is no subtitle. The box is a
  rounded rectangle, never a pill, its hint one short line ("Ask Claude, or paste a screenshot"),
  Send a round filled button with an arrow, grey while there is nothing to send, and a message's
  words keep a reading measure of about 70 characters (the redesign's second round, 2026-11-17:
  a three-line hint made the box a block on a phone). Why: an empty Chat said "Ask anything" three ways (the screen review,
  2026-11-11), and with its box under the header the box sat mid-screen on a phone and jumped to
  the foot with the first message (the redesign, 2026-11-16). (empty chat tests) On a phone the
  Chat reaches the tab bar exactly, its box above it, and the page's foot ("Private to you")
  starts under the first screen, never behind the tab bar (the redesign's second round,
  2026-11-17: an empty Chat ran 945px in an 844px window, its foot behind the tab bar; tired
  person test: the Chat footer).
- The frame is calm. On a phone the tab bar is the card colour with a hairline on top: the tab
  you are on has a soft clay capsule behind its icon, ringed in clay, its icon in clay and its
  name in ink at 600, the others grey at 400; To do's count is a clay badge at its icon's top
  right corner, past the glyph, and no other tab has a count. On a computer the place you are
  on in the side menu is the same soft clay fill ringed in clay, its name at 600 and its icon
  in clay, never a bar down its side; "Icons only" is a quiet grey control. A chosen place is
  never its fill alone: the fill is 1.1:1 from the page, so its ring reaches 3:1 (WCAG 1.4.11,
  1.4.1 in Icons only; the accessibility review, 2026-11-17), the gear's on Settings and your
  profile included, where a phone marks no tab. The phone's header has one title
  (on the Brief its greeting) and at its right the gear and the Chat button, which carries
  Claude's light as a small dot on its icon's corner, its state said in its name, a light that is
  a ring keeping its ring under the button's halo on the Chat screen too; on a computer
  the light keeps its own labelled place beside the Chat button. On a phone a sheet rises
  from the foot with round top corners and a small grabber; a sheet and a menu float on the
  overlay colour with a hairline and the floating shadow, a menu's rows a finger's height (the redesign, 2026-11-16: a grey bar with a red line on top, a dot after the title
  that read as "unread" and a bare "5" read as dated). (layout 5 and 6, menu tests, sheet tests)
- In Claude's work, four or more of one kind waiting, or finished, are one card with their
  count and the first few names; Show lists them. Nobody scrolls past fifty cards. (run test)
- Over Claude's work, with two or more things going, one short strip says what runs now and
  what waits, in the order Claude takes it ("Waiting:" for one, "Waiting, in this order:" for
  more), a big job running said as in a chat of its own, and a big job's card, once Claude picks
  it up, says it does not wait for other work. Work still waiting has no bar and no own-chat
  line, its title beside its dot and its state under the title where they do not fit on one
  line; its time line starts with a capital, its time left one piece ("About 7 min left"). Why:
  with several things asked for in a row nobody could tell what was queued, in what order, or
  why a resume seemed to sit behind small changes (issue #238); "Starts in a chat of its own,
  so it does not wait for other work" under "Waiting, in this order:", over one item and an
  empty 0% bar, said two things at once (the screen review, 2026-11-18). Waiting work says
  "Claude starts this next" in plain words, never "Claude's helper". Making a resume downloadable is a stage of the resume's own card,
  "On its way", never a card of its own (#237). (queue test)
- Claude's work says its count once, in the header's pill: where its words would cut a phone's
  screen name it says a short form that keeps a word ("2 busy", "1 question", "1 done"), never a
  bare number beside a spinner (the screen review, 2026-11-18); no line under its title repeats
  it, and "Nothing is sent." is not said over the cards. Each running or waiting card has its
  title, one short state with its clock ("Waking Claude · 1m 4s", never a chip and a line
  both saying it), its bar (none once it runs past its estimate: its time so far says how long,
  never a bar stuck at its end, #238), and Stop Claude at the end of the clock's line, never on a line
  of its own; in a narrow panel the state goes under the title rather than squeeze it. The
  sheet's Close and the panel's Hide are soft pills on the title's own line (2026-11-10). Its
  actions share the clock's line only while both fit, the words keeping a short line's width,
  else they take the line under it; a finished run's trash is in its corner on its title's
  line. Why: in a column of their own beside the words, three pills drew "38 messages ready to
  send." a letter a line (the screen review, 2026-11-11). (overlap test: crushed) A finished one is a compact row under
  "finished": its title and one-line result, the time small at its end, the whole row opening
  where its record lives (a person's work in Contacts on that person, a job's in Jobs, a
  draft's in its draft), its trash shown on hover or focus; no Done chip, no Open button.
  (the maintainer, 2026-11-05; Stop Claude tests, compact row test)
- **A laptop's Brief is one screen.** From 960px wide the Brief's panels are two rows (Today,
  Coming up and Next; Jobs, News and the numbers, with Waiting on you before them only when it
  names someone) that share the window's height, with the privacy line and the tip on one last
  row, so the
  page does not scroll at 1000 by 560, 1280 by 720 or 1440 by 900. Each list shows as many as
  its room holds and gives way below to one, its panel's own "All ..." opening the rest, at
  every width, two columns too: nothing is cut off inside a panel (Next three cut its third step
  in half at a tablet's width, the screen review, 2026-11-11); News,
  with no screen of its own, says "2 more" and opens them in place, measured as part of its
  foot while the Brief is fitted. On a short window (660px
  or less) the numbers are one line under the greeting, opening Progress with its chart. Past
  every list at one, Coming up's two weeks give way, the one thing there that says again what
  its rows say; no row is ever drawn over the tip and the privacy line, nor within 4px of them;
  and the calendar on Coming up's row is a square icon, so its time and "Read your prep" keep
  a line each in a narrow panel. Why: in a window 1003 by 701 the Brief ran 48px past it, and at
  1000 by 560 its second row was drawn 17px over the tip (2026-11-17). A
  phone scrolls. (the maintainer, 2026-11-05; fit tests)
  Three panels a row line up with the three above them, and where a short window's row has two
  (the numbers gone under the greeting), News takes two of the three columns. A panel is as
  tall as what it holds; only a Brief stretched to the window's foot lines its panels up edge to
  edge, and no panel is capped in height, so nothing in one is ever cut off (the accessibility
  review, 2026-11-17: at 300px Next, Waiting on you and Jobs cut their rows under a person's own
  text spacing). Every panel is a card, News and Your progress too (on the page itself they
  read as unfinished); a number's tile is the well's paper in light and raised in the dark,
  where the well vanished; Today is a clay wash in light and, in the dark, a card like the rest
  under a clay strip (a whole panel of clay read as a muddy block); stretched, Today's white
  card takes the room and its words start at its top, never at its middle with 60px of nothing
  over them (the redesign's second round, 2026-11-17). Today in Coming up's week is
  a soft clay fill with its day and number in clay, never a ring, which read as a key's focus
  stuck there (the redesign's second round, 2026-11-17). (fit tests, room tests, calm test)
- **Waiting on you never says again who Today or Next has**: a person on the messages card in
  either, named or among its "5 more", is theirs, and with nobody else waiting the panel is not
  drawn. Next's steps are whole rows to tap, each ending in a chevron, on a phone as on a
  laptop, and its way to To do says To do's own count, "See all 4", wherever that is at least
  what the Brief shows of it. Why: four lists answered "what next?" and Waiting on you repeated
  Marisol, a row of the messages card (the UX review, 2026-11-17). (calm test, room test)
- A Brief row is a line of words: what it is with its day inside it ("Read the prep for the
  phone screen · Wed 28 Oct, 13:00"), wrapping from its start, never centred and never the day
  a column of its own squeezing the words (the review, 2026-11-10, at the Larger size). (room
  test)
- **A panel uses the room its row gives it**, never content packed at the top over a hole
  before its pills. Worked out from what is drawn (`fitAir`), never a height tuned to one
  window, and only room the panel already has: a list's own small heading where it fits
  (Jobs' "Best match" under its line of applications ready to send, "2 applications ready to
  send", the person's words rather than "drafts ready to apply"), a short list's rows each in a soft box
  as Coming up's are, the rows a step of the spacing scale further apart up to 24px, and past
  that the pills a step under what they open, the spare room at the panel's foot. Your
  progress's chart grows into its room, up to 160px, and every booking on Coming up comes
  before its height and before a list's further rows under it: on a laptop where the bookings
  leave the chart under 96px, or Jobs room for its first three alone (a wider type, as
  Windows' and a Mac's draw), each takes what is left, never a booking given way for it
  (2026-11-18). (the maintainer, 2026-11-07: "u see how
  its bunched at the top? be smart about this"; room tests)
- **Your progress is jobs and people, chosen for the person.** At most four numbers, picked by
  the engine (`app_model._glance`) from what is true now: applied, interviews, offers;
  messages sent, accepted, replies, calls, referrals; and interviews or referrals through
  people. What moved furthest first, both sides where both moved, and never a nought beside
  real work: a month of notes and no applications shows the notes. Under them one line on
  what is working, only when the person's own numbers carry it (two groups of five or more),
  said as counts, never a cause. The weeks are applications and messages sent, the two chart
  colours, each named by a swatch in the line under them; one series where the person only
  does one. Its axis steps by 1, 2 or 5 times a power of ten, five lines at most, whatever a week
  holds (a week of 400 drew 42 numbers on top of each other, 2026-11-11). Progress leads with what the person has done so far ("14 applied, 3 interviews so far."), this
  week's own work after it once there is some ("This week: 5 applied, 3 messages sent."), never
  "This week: 0 applied." over fourteen applications (the UX review of the redesign, 2026-11-17),
  and its every application sits in a card on a computer as on a phone, its columns' words, the
  headings' and the hairlines starting at one line 16px in, and the weekly chart drawn to its
  card's width, at most 220px tall (the redesign's second round, 2026-11-17: three starting
  lines, and a chart 550px wide in a 1165px card; progress test: columns). It says the same, its "Each week" card open on its chart, every fold in it
  with the chevron Settings' rows use (folded, it read as a heading over an empty box, the
  review, 2026-11-10). (the maintainer, 2026-11-10: "not make it look like im
  doing nothing"; progress glance tests)

## Cards and lists

- Every item is its own soft card: a 1px line, rounded corners, no shadow, 8px from the next.
  Only what floats (a sheet, a menu, a toast) has a shadow. Nothing has a line down its side.
  (design test)
- A card reads top down: its top line (a kind or a score, the title, a state pill, the trash),
  one line of facts, at most one block in a soft grey box (a question or a suggestion), then
  its actions: one row of pills (Buttons, below). (layout 7, 8, action-row test)
- A name (a person, an employer) heading a card, a row or a line of facts reads as a name: the
  ink, semibold, underlined only under the pointer; a name inside a sentence ("Made for
  Tamsin") keeps its underline. "Why" and "Details" are quiet disclosures, the word in the ink
  with a chevron that turns when open. Why: underlines on every name and fold read as a page
  of errors (the redesign, 2026-11-16). (action-row test: a link inside a sentence)
- A person's initial sits on one of six soft fills that their id picks (`avatarFill`), the
  same on the Brief, in Contacts, in their card's header and in an employer card's People: one
  person is one colour everywhere, and no fill is a state's tint. Why: Marisol was blue on the
  Brief and clay in Contacts, every Contacts avatar the same clay, and the cards had none (the
  redesign's second round, 2026-11-17). (name cards test)
- An employer's card is everything the page holds about it: one summary line (its roles,
  people and interviews) with the person's bar's verdict as a state, in their words ("Meets what
  you asked for", "Below what you asked for", "Ruled out by your rules"; "Clears your bar" was
  the app's word, the redesign's second round, 2026-11-17) and the reason behind its "?"; its
  Next, where a reply is already written "See your reply to Juno", opening it with Copy and I
  sent it at no cost in Claude's time, never "Reply to Juno" (Chat's starters likewise offer to
  help reply only to someone with no reply written); its roles,
  people and interviews as rows that open; and last "What Claude found": at most three facts
  Claude's research saved, those checked against their page first and the newest first, each a
  short row in the ink with its page a quiet link under it and the day it was checked (the
  engine's `employers`, `app_model.employer_facts`). No research, no block; where the bar says
  nothing about it (no bar in the profile, or a name nobody has judged), no state. Why: an
  employer's name opened nothing, and then a card with none of what the app knew of the
  employer itself (issue #263). (employer card tests)
- A person's card: their initial and their name at its top, their state and employer as one
  line of facts; its Next the one task in its own words ("Send Tamsin your CV", who asked and
  when after it) with its one filled button and, where the task has one, its second step beside
  it (I sent it); where it stands as four steps on one thread (Written to, Replied, Talked,
  Referral), an 8px dot a step joined by a 2px hairline, filled green once done with a green join
  after it and its name in the ink at 600, the next one ringed in clay, one not yet reached a
  hollow ring with its name grey at 400 (done was told from not yet by colour alone, and forced
  colours drew all four alike: the accessibility review, 2026-11-17), its name under it and said
  in words to a screen reader, and the steps follow the record: a referral waiting on what the
  person was asked for is the ringed step, "Waiting on your CV" under it, until I sent it (four
  green dots read as finished while Next still said to send the CV, the redesign's second round,
  2026-11-17); then They replied where it can
  be said, and one soft "Update" with its chevron opening their rarer updates as a menu, a
  finger's height a row on the overlay (a call booked, the referral is over, they sent me a job),
  "Don't contact again" last and in red. Escape closes the menu, never the card under it. Why:
  four equal pills read as status tags beside the card's one button, a line of ticks as text, and
  "Next: Asked for your CV" did not say who (the redesign's second round, 2026-11-17). (person
  card tests, stepper test)
- "Also at <employer>" on an interview's or an application's card is a row for each other thing
  there, each naming its object: a draft made for someone is "Your CV for Tamsin", any other
  "Your application: <role>"; a role found there is its title over its fit, its town and its
  stage in Jobs' words, "71 fit · Manchester · not applied yet" (`relLabel`, `alsoJobLine`).
  Why: "Your draft" named nothing and "A role found there" said nothing the row did not (the
  redesign's second round, 2026-11-17). (name cards test)
- Every card's sheet is 680 wide on a computer. An interview's card never holds its prep: its
  Next says where the prep is, with Read your prep, or "Get your prep: ..." while there is none
  (a lone "No prep yet." in an empty column of a 960 sheet said it twice). (name cards test)
- **A prep is a place of its own** (issue 365: the whole prep sat at the foot of a card, under
  everything else, minutes before a call). Read your prep, wherever it is offered (an
  employer's card, an interview's, To do, Coming up, the Brief), opens it full screen at its own
  address (`#interviews/prep~<interview>/open`): the live prep below where there is one, else
  the prep as the engine read it, opening on the one-screen summary ("Before you go in", then
  "Likely questions", each a plain line in the ink and a tap to its answer), then every part
  in view under its own heading, nothing folded, with the live prep's bar of chips to each part
  staying at the top and its head's one pill, Practise with Claude (Update my prep quiet beside
  it, then Add to calendar). A question's follow-ups are drawn under it, each with its own, a step in a level, any
  depth. A prep the engine could not read into parts is parted by its own headings, its
  one-screen summary first and the questions under its questions heading listed there.
  (prep place test)
- **An interview's round is the prep's own screen** (issue 367: a prep to read was not a way to
  get ready), drawn from the engine's `round` on the interview and laid out as the round guide
  the maintainer set as the model. Read your prep opens it wherever there is a round, a live
  prep included, and an interview's card holding a live prep opens it with "Open your round";
  the round's head offers the live prep back as "Read it as you'll say it". Its head: the day,
  then how long to go in large type ("Tomorrow", "3 days to go"), where and who, today's step of
  the plan ("Today: ..."), how ready they are as one plain sentence ("You're about halfway
  ready (55 out of 100).") over its one next step and a quiet line of what was done, then
  Practise, its one filled button, with Practise with Claude beside it; a round still to come
  with its day booked also offers A coach for this round, quiet, which asks Claude under the
  interview's own card and is answered there (issue 371). The one-screen summary
  leads with who they meet (each with what is known of them and what they are likely to ask
  about), the format and the cheat sheet, then Before you go in and the likely questions as
  before. The parts, a chip each and only where the round has something: On the day (in person
  only, before the questions), Questions, Stories, Numbers, Cases, Your part, Plan, then the
  prep's own parts. **On the day** says getting there, bring and wear, the day's times, the last
  five minutes and the whiteboard, each in its own soft box; a fact the engine does not have is
  "Not known yet" in the quiet grey, never filled in, and a box with nothing to say about the
  last five minutes or the whiteboard is not drawn. "Confirmed" or "Not confirmed yet" says
  where the plan stands, and Confirm the plan asks Claude under the interview's own thread (the
  `talk` work a card's question is), its answer under it; the page writes nothing to the plan
  itself. **Stories** are soft cards (title, trigger word, points) over a grid of a story a row
  and a likely question a column, the story's home a filled dot and its backups a ring, the key
  said once over it; under 760px the grid is a list a story, its home named. **Numbers** are a
  value and what it is a row; Drill hides every value behind its own Show, and Show them all
  puts them back. **Cases**: the prompt in large type, its steps a row of numbered soft steps
  that wrap, its numbers drawn as bars against the line of what is needed (the shortest in the
  clay), its picture as written in a monospaced box that scrolls inside itself, and Done, which
  keeps the day it was worked through; Mock interview with Claude plays the person they meet
  most likely to set one, named in its label. **Your part** is the project's steps in a row, the
  ones the person leads in the soft clay with "You lead". **Plan** is a day a row, today in the
  soft clay with "Today", the days gone by grey. **Practise** opens the flashcards full screen
  at their own address (`#interviews/practise~<interview>/open`): a row of filters by part and
  by who asks (a card anyone may ask is in every interviewer's set), the card's place and how it
  stands, a 90-second clock that waits for "Start the clock", counts down and never stops
  anything, the question in large type, Show the answer, then the trigger word, the points and
  the follow-ups, and "How did it go?" over Got it (filled), Shaky and Missed. Missed cards come
  back first, then the ones due, then shaky, then new, then the rest. Each mark is written to
  the page's `practice` records under the card's id, with every mark and the day it is next due:
  1, 3, 7 and 14 days, Got it a step on, Shaky the same step, Missed back to 1 (app.js
  `practiseDue`, the page's one copy of the engine's rule). Nothing is recorded but the mark,
  and the screen says so. (round screen test)
- A prep's hint names the day the prep was made for (the engine's `prep.for_day`), never the
  round's day now; where the read-aloud prep is held back, one plain line says why: the round
  changed since it was made (`live_moved`, what changed, its days in words) or it is being
  checked again (`live_unfit`), and this is the prep until Claude makes it again (issue 369).
  A prep written by hand with no read-aloud prep says so in one plain line (`live_none`), and
  one more line counts where it disagrees with the interview's record (`prep_checks`), never
  quoting the record's file names (issue 369). (round screen test)
- A table in a prep is a table wherever a prep is drawn, read from the prep's own Markdown or
  from the lines of a part the engine read, never its raw "|---|" lines; under 600px each row
  is stacked, every cell under its column's name and an empty cell left out (issue 368).
  (prep table test)
- A job's fit is one ring wherever a fit is shown (a job's card, the Brief's jobs, a sheet's
  rows; app.js `fitRing`, app.css `.fit-ring`): its number in the ink inside, drawn as far round
  as the fit goes, green for a strong fit and grey below it (the muted grey for good, the edge
  grey under that), never blue, which is for work in progress and focus, and never red; 36px on
  a card, 28px (`.sm`) in a row, and "fit" after it wherever it is drawn ("79 fit", never
  "Scored 79"); "Fit 84 out of 100, strong" is its own name to a screen reader, and its tip
  says "How well this job matches what you want, out of 100". Why: a bare "84" in a tinted blob
  was read as nothing (the usability review, 2026-11-16), the Brief's green pill, the card's
  ring and the sheets' "Scored 79" were three ways to say one number (the redesign, phase 2,
  2026-11-17), and on Jobs and the Brief, where jobs are ranked, nothing said what "71" was (the
  redesign's second round, 2026-11-17). (fit ring test, calm test)
- Two devices that said different things about an application are asked as one plain
  question, "Did you apply to Quayside Foods?" with "Yes, I applied" and "Not yet", each
  answer the engine's own action, and nothing under it about the devices. Why: "Two answers
  about Quayside Foods: Your phone said applied at 09:12 ... Which is right?" read as an error
  (the redesign, 2026-11-16), and "Your phone and your laptop said different things." named a
  fault nobody could act on (the redesign's second round, 2026-11-17).
- Jobs is one list of the jobs you might apply to, each once at its own stage, and Applied beside
  it. A drafted job stood in Found and again in Drafts, and acting on it meant flipping tabs: now a
  drafted job is its draft's card, carrying the job's fit and reasons, a job being drafted shows
  its progress, and a find offers Draft this. The list reads in its stages, each under a small
  heading once there are two (Needs your answer, Ready to send, Being written, New), best fit
  first within each; the tab, the summary, the menu and the Brief count the same two things,
  drafts to send and jobs to look at. **Each stage has one name everywhere** (app.js
  `JOB_STAGE_WORDS`, `applyStages`, `jobStateWord`): the summary says the headings' words in
  their order, then the fold's count, "4 to apply for: 2 ready to send, 1 being written, 1 new.
  2 to confirm."; the total is the parts added up, and a "Did you apply?" is never in it: it is
  counted once, the fold's count, the same number on Jobs and the Brief, which says it as "2 to
  say if you applied" (`applyStages` confirm), its first part naming the applications ("2
  applications ready to send") unless three stages are owed, when the words alone keep the
  line to two lines of a laptop's panel. Why: "5 to apply for" over parts adding to
  4, "2 to confirm" on Jobs and "1 to confirm" on the Brief (the screen review, 2026-11-18). A
  job being written that asks you something (not "Did you apply?") needs your answer, under
  that heading and in that count, never "Being written" beside its "1 question for you"; a card's pill is the same word, left off under a heading that already says
  it, and a question waiting on you is the card's pill, "1 question for you"; an employer's
  card says a role's stage ("Being written", "Did you apply?"), and a closing day in Coming up
  the same ("Did you apply? Answer in Jobs."). A draft whose files are still to come, or one
  Claude makes again by itself after a check ("The CV runs to a second page: Claude makes it
  again next"), is being written, never ready and never waiting on the person. Why: one job was "waiting on you" in the summary, under "Being written"
  with a "Drafting" pill, and "Not applied" on its employer's card (the redesign's second
  round, 2026-11-17). Every "Did you apply to ...?" waits in one fold straight under the list
  (To do asks them too; above the list it would stand between the switch and the first card),
  closed until opened, "2 jobs to confirm: did you apply?", each one the same card whatever
  asks it (`confirmCard`): the role with its fit ring where the job is known, the employer and
  the place, the question and its answers in the grey box ("Yes, I applied", "Not yet"), the
  trash top right as on every live card (the draft's or the job's own; for a question with
  nothing else behind it, its own "Skip this role", then not said again among the answers) and
  no More (one was a To do card and one a whole draft card with other answers, the redesign's
  second round, 2026-11-17); in the list
  while several are being selected, to be ticked; and a draft asking it offers no "Apply on their site" while it is open. A posting
  that has closed waits under the list ("1 closed: Show"), as do the jobs you hid ("1 you hid:
  Show") and what the search's rules left out ("41 that did not fit: Show"). Why: the first
  screen was two "Did you apply" questions, then cards scored 71, 66, 79 and 84 with nothing to
  say the first were drafts, and "set aside" and "left out by the search" read as the page's
  doing (the UX review of the redesign, 2026-11-17). (jobs page tests, jobs fold test)
- Applied is ordered by what comes next, the nearest first: an interview by its day, then a
  follow-up by its day, then the rest newest first; "I heard back" is a quiet control beside a
  card's next step, its words under the card's own where it leads a line, wrapped under a pill
  and its gauge included, and 16px from a gauge before it (a quiet button leading a line was
  17px in from the card's words, and after "6 min of Claude" read as the gauge's words: the
  redesign's second round, 2026-11-17; on a phone, wrapped under "Prepare me · 6 min of Claude"
  it stood 20px in where under a lone pill it was flush, the screen review, 2026-11-18; applied
  tests: I heard back). Why: the nearest interview (Wed 28 Oct) stood under a later one (Wed 4 Nov),
  and five cards each ended in an equal grey "I heard back" (the UX review of the redesign,
  2026-11-17). An application owing a follow-up says so in clay, "Follow up by Wed 28 Oct"
  ("Follow up now" once its day has come), and "Follow-up ready" only once a follow-up is
  written to send (`followWord`): "Follow-up ready" in blue beside "Draft the follow-up · 2 min
  of Claude" said something was ready that was not. What has finished (not this time, closed,
  withdrawn) waits in the fold under the list, "9 finished: Show", once a day has gone by, one
  finished today staying in sight with its Undo; "Not this time" and "Closed" sat in the live
  list (the redesign's second round, 2026-11-17). (applied tests)
- On a phone, Jobs' search takes its own row under the To apply / Applied switch once the list
  is long: beside it the switch was squeezed unreadable (the review, 2026-11-05). Every other
  control row stays one row.
- Jobs' header is the same on both tabs: its title, its one short line (one line on a computer:
  what closes soon is said on its own card, never a second sentence) and when it searched, with
  Find jobs and then "Add a job you found" and your resume as soft pills beside it, as Contacts'.
  Your resume is that one link on every tab, and it opens its card on Your profile; To apply has
  no card of it under the list as well. Why: "Your CV" twice on one screen, the link leading to
  the card a scroll below it (the screen review, 2026-11-18).
  Applied leaves out Find jobs, which does nothing for applications already sent; and "Add a
  job you found" is never only "Add a job", which Your profile says of a past job ("Add a past
  job") (the redesign's second round, 2026-11-17). What
  Claude is doing is the header's work pill and each card's own line, never a line here. While
  a search runs, Find jobs steps aside (as Find people does on Contacts): the header's work pill
  and the search's own card say it, "Finding jobs · about 5 min left", with no gauge. Why: a
  "Finding jobs" pill in the screen's header beside the work pill and the open panel was the
  same thing three times, and with the panel open a tap on it did nothing (the screen review,
  2026-11-18); "38 min of Claude" beside it read as the wait (the screen review, 2026-11-11).
  (going-on tests)
- A Jobs card says its facts on one line where its column is 840px or wider, and in at most two,
  broken between facts, beside Claude's work on a laptop (the redesign, 2026-11-16: at 15px seven
  facts do not fit there) (the employer, the town, never its region and country,
  when it was posted and found, the pay where stated) ending with its details fold: "Why"
  where it has a score, else "Details", short labelled rows in one size and one tone (why it
  scored, a watch-out apart, worth knowing, skills, the posting, "Also at" the employer by kind,
  each link naming what it opens, and last "Change the details", which corrects its title, pay
  or place). More holds only the rare actions; a card with none has no More.
  The last fact and "Why" keep together at the line's end, never "Why" alone on a line, and a
  draft's lines are a card's 8px apart, as a find's are (2026-11-10). Each fact is kept whole, a
  line breaking only at a dot ("Posted 5 / days ago" broke mid-phrase). On a phone the facts are
  two lines at most: where it is (the employer, the town, how it is worked), cut short with "..."
  if it must be, then the pay and the closing day, "Why" at the end; when it was found, and when
  it was posted where it has a closing day, are its details' "When" row. Why: three and four
  lines of facts on a phone (the redesign, phase 2, 2026-11-17). **The pencil is only for asking
  Claude to rewrite what it wrote** (a document, a message, a prep, the brief): what changes a
  fact is said in words where the fact is, never a pencil and never under More, which holds no
  way to edit (the maintainer, 2026-11-05). A job's title, pay and place are "Change the
  details", the last line of its details on every screen; a booked call's day is "Change the
  time" beside it. Why: the Jobs tip says to use the pencil on anything Claude writes, and a
  pencil beside a job's facts or a call's time changed a date or a title, not Claude's words
  (the redesign's second round, 2026-11-17). (jobs page tests, layout 16, room test)
- A dot between facts never starts or ends a line, and a day said in words ("Sun 20 Sept") is
  never broken over two: a dot is held to the word after it, and one a line would still start
  or end with goes out of sight (app.js `wordsAdd`, `sepFit`). A file's name or the page's
  address wraps only after an underscore, a slash or a dot, never inside a word: a part that
  does not fit after the rest goes to the next line whole, and only a part longer than a whole
  line breaks inside itself, at its hyphens. Why: "·
  Applied 3 Nov" with nothing before it, "Interview · Supply Chain Analyst ·" over a pill, a
  row's "· Recruiter" under its name, and a name broken after its 41st letter (the screen
  review, 2026-11-11); the page's 36-letter id broken at a hyphen in Chrome where it fitted a
  line of its own, and between two digits in Firefox (Everywhere, 2026-11-17). (overlap test:
  separator, crushed; settings link test)
- A Jobs card's actions are the one row of pills of Buttons, below: one filled next step, two soft
  pills at most, then More. What was checked is the documents themselves, a row each in a soft
  well, a hairline between: its icon, its name ("CV", "Cover letter"), "1 page · checked", then
  Open (the file, where it is on the page) and its pencil, 36px (the redesign, phase 2,
  2026-11-17: grey capsules "CV ✎ letter ✎" after "All checks passed:" read as tags, and before
  them bare pencils on the line read as stray marks); the one made for a person says only that
  its checks passed. The well and a card's line of Claude's work keep a reading measure (720px),
  so Open, the pencil and Stop Claude stay near their words on a wide card. Why: at 1970px wide
  the download icon stood about 1,000px from "1 page · checked" and Stop Claude about 1,200px
  from its words (the screen review, 2026-11-18; controls-by-words test). The pencils open the
  Tweak panel; "Change the details" in a job's details
  corrects its title, pay or place, code only. What Claude can
  do by itself is never a button: a draft's remake after a check with its fix in hand, and its
  files, are queued by the view, and the card says what Claude is doing. Every control that wakes
  Claude carries the gauge; the sweep tags each control Claude-waking or code-only. A warm route
  is said one way, in the card's soft grey box. (layout 7, 8; sweep test; jobs page tests)
- A form's own questions, and changes to a resume or letter, go in the one box under a draft's
  or an application's More ("Questions on the form"); the answers come back on that card, each
  with its Copy. Work a card asked for is said on that card in the words of its card in
  Claude's work, with Cancel while it waits or runs, why it failed with Try again, and Done only
  once its result is on the card. (form questions tests)
- A state is a small tinted pill in words a person uses, never a code word: ok green, info
  blue, warn amber, bad red, held violet, waiting grey. (status audit, colour tests)
- A booked round or call asked for and not confirmed by them yet says "Not confirmed yet",
  a grey pill on its row in Coming up and on the Brief; the box of the same words is there
  wherever its day is given, and booked again without it, it is confirmed. Why: a day only
  asked for read as fixed (the maintainer, 2026-11-05). (not-confirmed tests)
- Coming up is a card a day: under the day ("Wed 28 Oct", with a "Today" or "Tomorrow" capsule
  beside it) one card of its rows, 8px under the day's line as a Jobs stage's card is under its
  label, the line its words' own height (the capsule's where it has one), a hairline between
  the rows inset 16. Why the line's own height: held at 24px for a capsule most days do not
  have, it put Coming up's first card past a phone's first-item line in Firefox (Everywhere,
  2026-11-17; layout 1). A row is its time in a
  steady 64px column (tabular, semibold; "End of day" and "All day" in the quiet small words,
  each on one line, the column 5rem on every row of the day that has one, its other days keeping
  their titles' width: in a phone's 56px "End of day" broke over two),
  what it is in a card title's size, one line under it saying what kind it is with a chip for
  its prep ("Prep ready" green, "No prep yet" grey), and one More at its end (36px, 44 on touch)
  holding Add to your calendar, Change the day and taking it off: nothing reserves room for a
  tool a row does not have. The whole row opens what it is. Only the next interview whose prep
  is missing carries "Prepare me" on its row (a practice day leads with "Practise 3 questions",
  as To do does), and the next interview whose prep is ready carries "Read your prep", as the
  Brief offers it (it said "Prep ready" with no way to read it, the screen review, 2026-11-18); a row with no time yet has a soft "+ Add the time" under what it is. The
  Brief's Coming up says the next interview's prep, ready, as a soft pill under its title, "Read
  your prep", the others' in the quiet words ("No prep yet") at the end of their time's line,
  never a line of their own (two rows a line taller each squeezed the progress chart under them on
  a laptop, 2026-11-18), and never underlined words; "Prepare
  me", with its gauge, is on Coming up's row and To do's card, as beside it on the Brief it
  grew the row after the panel was fitted. Why:
  seven cards under day headers, icons floating mid-card where a missing trash left its slot
  empty, rows 87px tall with an inline pill against 68, and titles smaller than the same
  interview's on To do (the redesign, phase 2, 2026-11-17). On a phone what a row is and its
  chip share the line under its title where they fit (the maintainer, 2026-11-10: "inline and
  things are good"). (room test, coming up tests)
  A time from another zone ("15:00 Toronto time (20:00 here)") wraps inside its own column,
  the time here kept whole under the person's clock, and the column is wider on every row of
  the list alike, so the rows still line up. Why: held to one line it ran under the title, over
  the row's line of facts and into its pill on a laptop (the maintainer, 2026-11-11).
  (overlap test)
  The time here names its day where the device's day is not the one the time is under, on
  Coming up's rows, the Brief's Coming up and an interview's card alike ("13:00 London time (Thu
  3:00 here)"); on the same day it is the clock alone. The column is as wide as that needs: 8rem
  on a phone, 10rem on a computer, where "(Wed 23:00 here)" is 7.6rem in the widest type the
  checks draw. A 12-hour clock's "(Wed 11:00 PM here)", wider than a phone's column, breaks after
  its day, never through its clock or out of the column. Why: 13:00 London time on Wed 28 Oct is
  3:00 on Thursday in Kiritimati, and under "Wed 28 Oct" a bare "(3:00 here)" read as Wednesday
  there; in 6rem the day ran 25px into the title (issue 334). (here-day test)
- Coming up's Interviews list is what is still going, by its day: what is ahead, then a round
  had and waiting to hear back. An interview that has ended (they said no, you withdrew, no
  reply, hired, an offer turned down, closed) is finished at once, however recent its day: it
  waits in the fold under the list with the rounds had more than two weeks ago, "2 earlier,
  finished: Show", sorted as they are, the newest first, and it is never a row in By day. Its
  card says how it ended in its pill and offers nothing more to do: no "I heard back", as there
  is nothing to hear, no trash and no Read your prep, the round it was for being over. Why: an
  interview the person withdrew from sat among the live ones, above "1 earlier, finished:
  Hide", its card still offering "I heard back" and "Read your prep" (the maintainer,
  2026-11-18: "surely me withdrawing should be under me finishing"). (finished interviews test)
- Every message drafted and waiting is one card, "Messages to send (N)": the drafted
  replies and follow-ups, the week's first notes and the ones to check first together, a row a
  person, each opening their draft in Contacts, and one button opening Contacts. A row Claude
  is fixing says so; one only the person can settle says "Check first". N is the engine's one
  count (`app_model.to_send`), the same as Contacts' "N messages to send". Why: three cards (drafted,
  first notes, to check) said one thing, and their counts disagreed with Contacts. (drafted
  messages tests)
- A note waiting for its person's profile is not ready to send, so it is not on that card:
  everyone waiting on a read is one card (`app_model.to_read` with the reading list), however
  many, saying when the reading happens. Where the page cannot read (a phone, the web) its
  title says where to open it ("Open your page in the Claude app on your computer to read 3
  profiles"); where it can, it reads by itself and the card says so ("Claude reads 3 profiles
  by itself", "Claude is reading 3 profiles" with its spinner), with Read them only to open its
  tab the first time or to try again after trouble. Why: "when exactly is this waiting for
  claude thing going to happen?" (the maintainer, 2026-11-07). (waiting-note tests)
- **An interview's live prep reads full screen, one interview in the order it runs**, laid out
  as the maintainer's call-prep page (2026-11-10: "this is what i want ... more tailored to
  interviews"), on every screen, and kept open beside the call. **Nothing needs opening before
  it can be read** (the maintainer, 2026-11-11): there is no fold, switch or "Show" in it. The
  head: the day and the drafts the person asked for in one quiet line under the title (in large
  type over lines of their own, At a glance began past a phone's first screen where the words
  drew longer, the German run, 2026-11-12), then one pill, Practise with Claude (Update my prep
  and the calendar stay on its card in Coming up). Then the bar, the one
  thing that stays at the top while the prep scrolls, one solid ground flush with the header
  down to under its chips: find ("They asked..."; "/" goes to it, Esc clears it) with "Points
  first" or "Script first" beside it, never after the chips, and under them a chip to every
  part, then Stories and Your notes, one row on a phone that scrolls sideways inside itself, its
  far end fading. One chip is filled, the part whose heading was last scrolled up to the bar
  (the first part from the top of the prep until the next heading gets there; at the end of the
  prep, where the last parts cannot get there, the one tapped, else the last in view), marked as the
  prep scrolls (the one thing that changes by itself) and kept in view in its row as the mark
  moves, a row moved sideways by hand left where it was put until then; nothing else
  looks filled, a chip under the mouse underlined instead of shaded; a part with a known
  question wears a gold dot, the chip's name and hover saying why. A jump on a phone lands under
  the bar as it will be once there, the bar one row before the scroll starts and holding its
  shape until it ends (Safari stops a smooth scroll where the page changes shape under it). On a
  phone, once the prep is read under the bar, find, the order and the chips are one row, the bar
  keeping its room in the flow so nothing under it moves, whole again near the top and while find
  is in use. The bar's name for a screen reader is the timing in a line ("60 minutes in 5 parts,
  the last 7 minutes for your questions", a day of interviews in hours). Then At a glance, in a plain box:
  what they are known to ask (else the first likely question) with the part it is in and its
  gold dot, and two questions to ask them, each a plain line in the ink, never drawn as a link,
  and a tap to its place, and a guessed kind of interview said there with "Not this kind of
  interview?" one tap from the right one. **The opening is on the screen once** (the
  maintainer, 2026-11-12: At a glance, Say first and Tell me about yourself each said it): it is
  Part 1's Say first, never At a glance as well, and an answer whose first sentences say what
  its part's Say first says starts at "Start with your lines above, then:", a tap back to them.
  A test taken alone has nothing to say first: its parts keep in mind how it works. **The
  reading column uses the width** (up to 1200px, 1080 drawn on a 1440 screen; a narrow column
  between wide empty margins, the maintainer, 2026-11-12), and from 1180px a part's Say first
  and its questions sit side by side, Say first staying beside them under the bar as they
  scroll by wherever it fits between the bar and the lifelines. Each part: a small-capitals
  line (its number and minutes) and its title over a rule; "Say first" in a plain box, each
  line a bullet, the line to end on in italics, and under them all one quiet line, "They may
  follow with:" and the questions those lines may bring, a gold dot on one they are known to
  ask, each a tap going to its answer and marking it until a moment after it arrives, never a
  pill between the lines being read aloud (the maintainer, 2026-11-12); then its questions as
  cards, the question first and who asks after it, small, a gold dot on one they are known to
  ask. **What is read aloud is the large type**: the lines said first, the line to end on and
  the script, a quarter larger than the words round them (a step less on a phone), with room
  between the lines and never more than about 95 characters a line; the labels, who asks and
  the notes under an answer are small and quiet. **Every answer shows both ways at once**: the
  script to read aloud (full ink) and the same answer as points (the first one bold and
  larger), in the order the person picked, the second under a thin rule; nothing redraws when
  they flip it. **Follow-ups are choices, never folds of the answer**: under an answer, "They
  may ask next" and a row a follow-up; the one tapped opens both ways of its answer in place,
  under its own row, with its own follow-ups as rows under that, three deep, the other rows
  staying where they are; the rows on the open path are filled, a tap on one closes it, and
  each open answer ends with the way back up ("Back to “...”", or "Close this answer"), the
  row tapped keeping the focus (the maintainer, 2026-11-12: "more dynamic"). The follow-ups after any story are said
  once, at the part's foot ("After any story here, they may ask"), never under each question.
  The questions to ask them sit in the last part, each with what to ask next to each likely
  answer as a plain line ("If they say ... → ask: ..."). Find looks through what to say, both
  ways of every answer and every follow-up at any depth, and a follow-up it finds is picked so
  its answer is in view. Then the stories, each once with the questions it answers, and the
  notes that are the person's alone, pay and notice among them, with the answers to avoid as a
  plain list, last in a gold box; the last line says Claude does not join, listen or record. A
  term is a dotted word inside its sentence, never a pill: it opens a small box (at most 272px
  wide) under the line after its own, or over its own line where that would not fit, never
  covering the line being read or the next one, between the bar and the lifelines, and never a
  panel or a dimmed page, saying what it means, what it means here and what it is like, with
  More for an example and the technical answer. A mouse moved onto the word and kept there 700ms
  opens it, never a word the text scrolled under a mouse left resting; leaving the word and the
  box closes it; focus opens it at once; a tap opens it until Esc, a tap outside or a second tap,
  the focus a tap gives the word being that same tap on a touch screen, never a first one. An Esc
  used inside the prep never also closes it.
  It never takes the focus, and nothing moves when it opens. Numbers in what to say are bold. At
  the foot of the screen, flush with it as the prep scrolls, a row of lifelines, each labelled
  by what it gives (Give me a moment, Could you repeat that?, Don't know it, and Salary, My
  notice and Where I'm based where the notes hold them; "Moment" and "Pay" were too terse under
  pressure, the maintainer, 2026-11-12), wrapping to a second row on a phone, a label wrapping
  inside its pill, never scrolling one past the edge: a tap says one line over the row itself, labelled
  "Only for you", never above it over the answers; it fades after a while, and a tap on it or
  Esc closes it at once. A coding part with steps says first what to say, then the problem as
  they set it and its answer, then its cockpit, all in view: what to ask before typing, the
  steps as a short checklist (a step's name and its line in one run of words, the next one
  marked, ticks kept only while it is open), what to say when stuck, the edge cases to name,
  handy code with Copy, and what to say you would do with more time; its other questions come
  after. Practice opens only from Practise 3 questions: each
  answer waits behind one "Show the answer" in place of both its ways, to be said first and
  then checked (the UX review, 2026-11-10, U-4), for that opening only, so the prep read on the
  morning of the interview shows every answer. Every id in it carries the interview's, and its
  listeners are on its own root. Two of the page's rules give way here to the call-prep page:
  labels are small capitals, and an answer is drawn larger than the words around it, to be read
  at a glance mid-call. The words, the order and the timing are the engine's
  (`interview_live`). (live prep tests)
- Many of one small thing are one checklist card, a row an item: each row has its own next
  step and Done beside its trash, the trash keeping the rest (They replied, Tomorrow, Next week,
  the person's choices), and the card's own actions keep to the card's anatomy above.
  Its count is in its title ("Messages to send (7)"); its pill never says it again: only how
  many are overdue, where any are, and once one is done how far it has gone ("2 of 7 done").
  Why: "7 to send" over "Messages to send (7)" said one number twice (the screen review,
  2026-11-11). The quick answers' "1 of 4" stays: it says which question you are on.
  A row is two lines on every screen, at least 48px tall, a hairline between rows: who it is,
  with where they work, on the first, one line cut short with "..." rather than wrapped; how it
  stands (the kind, the day) muted on the second (the redesign's second round, 2026-11-17:
  "Noor / at Brackenridge / Advisory / First note" ran four lines beside its button), the name
  given all the room its buttons leave: on a phone the trash is a finger's width, reaching into
  the card's edge, and the name 8px from the row's button ("Noor at Brackenridge Ad..." was cut
  with 20px to spare, the screen review, 2026-11-18). The row
  spans the card, its trash at the card's edge (rows stopping short left the trash a column in
  mid-card, the screen review, 2026-11-11), and its buttons sit together at its end, just
  before the trash and 16px from it (the redesign, 2026-11-16: 8px from "See the draft" was
  one slip from putting someone away), every row's starting at one edge (the rows share the
  list's columns). Why:
  held a reading width from the name (the review, 2026-11-10: the button sat 650px from it),
  the buttons stood in a column halfway across the card with empty room after them and the
  trash alone at the edge, two places to look (the maintainer, 2026-11-12). A row's line of
  facts is one run of words, its dots kept wherever words stand on both sides of them, never
  a hole mid-line. A row's button and its trash keep one line at any width, the words beside
  them giving way (at a tablet's width the trash fell under its button, 2026-11-11).
  "Messages to send (7)" says in one short line under its title what went this week ("3 sent
  this week."), never a sum to do against a weekly figure and credits left; its time in the
  calendar, "Set a time to send", waits under its More. On a phone (480px and under) each row is
  one tap to its draft, a 16px chevron at its end in place of "See the draft" (its name still
  "See the draft to Juno"), its trash an icon at the row's end with a finger's target, and the
  line under the name one line, cut short with "..." (the redesign's second round, 2026-11-17:
  the button and the trash took 55% of each row and cut the names short; calm test: one tap).
  (layout 8, one-card tests, room test, overlap test: alone)
- One "?" a card at most, after the last word of its line, and no more than three on a first
  screen. (design test, budget test)

## Contacts

One page, one card a person: what to send them and where they stand, together. (contacts page
tests, `tests/test_contacts_is_one_page_with_each_persons_draft.py`)

- No People and Messages tabs: each card shows the message drafted to them under their name,
  open, and folded by a tap on its heading. Why: the person and what to send them were two
  tabs apart, so one reply meant finding the same name twice.
- "I sent it" takes the message off the card at once; the person then waits for their reply,
  or for the follow-up when one is due. Why: a sent message is done, and the card says what
  happens next instead.
- People with a message drafted come first, then who needs you, in the engine's order
  (`app_model._people`). A message with nobody on the list (an application's follow-up) is a
  card of its own among them. Why: what is already written is the quickest thing to finish.
- The cards use the whole width: where the list holds two cards of 620px or more they stand
  side by side, as many as fit, in the list's own order row by row (first and second along
  the top), so reading and the keyboard go the same way; each card is its own height, and the
  On hold group's cards stand the same way. A phone and a narrower window keep one card under
  the other. The draft keeps its reading measure inside its card. Why: on a 1970px window one
  card ran the whole width with its draft at the measure and its pills under it, so the right
  half of every card was empty and the screen looked cropped far to the left (the maintainer,
  2026-11-18). (contacts width test, `tests/test_contacts_uses_the_whole_width.py`)
- Someone you have written to has one main button, "They replied". It opens a labelled box
  right under them, "Paste what Juno sent", with one filled "Draft my reply" (the screen's one
  filled button while it is open). A reply already kept opens the same box, asking only what
  to say back. Why: the paste is the one step the person must do; it cannot be tucked away.
- Draft my reply queues the reply for that person (a "They replied" action, which queues the
  reply work) and frees the box at once, so ten replies go in one after another without
  waiting for any. Why: someone talking to many people pastes several in a row.
- From then the card says where its reply stands, in one line in Claude's work words, read
  the way its work card reads it (Saved, Waiting for Claude, Next, Waiting its turn, Claude is on it
  with the spinner and, after a few seconds, its clock). Read from the tap and its work item,
  never from this tab's memory, so it is the same after a reload or a live update. A reply not
  yet made into work joins the end of the line: "Next" only with nothing waiting ahead of it,
  else "Waiting its turn", as its work item will say. Claude's
  draft lands in that same card, ready to Copy and "I sent it". Why: with ten queued, each
  card shows which are waiting, which is running and which are done.
- The line has one quiet control. Cancel, while it waits or runs: a tap Claude has not taken
  goes at once with the pasted words back in the box; waiting work stops at once; running
  work says "Stopping after this step", then "Stopped". A reply finished but not on the page
  yet says "Finished · Putting it on your page" and the draft replaces it when it comes, never
  "Done" over nothing. One that failed says why, with Try again. Why: nobody is left
  wondering, and nothing they pasted is lost.
- On the card's face only what is done every time: the name, its state, the trash; one line
  of facts, the latest exchange only ("You wrote 2 Nov", "They replied 3 Nov"; when you
  first wrote and how many messages each way, the engine's `exchange`, are on their page); in
  the corner what is next for you: "Ready to send" while a draft to them can go, whatever its
  kind, else where things stand ("Not written to", "Talking"), the same on their page (the
  screen review, 2026-11-11: Wren's said Ready to send and Ash's, as ready, Not written to); the draft with
  the pencil at the right end of its heading line ("Connection note", "Reply · LinkedIn": one line beside it on a phone, the screen review, 2026-11-11),
  the words taking the bubble's whole width up to a reading measure, and on a phone the whole card's: only the name
  sits beside the initial (a subject's Copy an icon at its line's end, never alone on a line);
  then one row of
  pills under the draft: Copy and I sent it side by side, the two steps of one task, Copy the
  card's next step drawn as every card's is (the screen's first filled, every other the one soft
  look, never outlined); once copied I sent it is the filled pill and one line under the
  row says where to paste it ("Copied. Paste it in LinkedIn."), a copy that failed saying so
  instead; at most one more soft pill ("They replied", or Open their profile), and More. With a
  message on the card, "They replied" is the soft pill beside I sent it, and waits under More
  only where Open their profile already stands there (the redesign, 2026-11-16: under More it
  was not found when they wrote again before the message went). Copy is the draft's own tool,
  never counted against the row's two soft pills. Every long draft after the first, a paid
  LinkedIn message too, shows its first two lines, with "Show all" only where they hide something, which opens it in place (Copy
  copies every word); the first draft on the list is drawn whole. An email's subject is one run
  of words, "Subject:" and the words wrapping as a sentence does, its Copy at the run's end (the
  redesign's second round, 2026-11-17: a paid message was left four lines long, a two-line one
  offered Show all over nothing, and a wrapped subject hung in a column of its own; one-family test, room
  test: subject) (the redesign, 2026-11-16: ten drafts drawn whole were a wall of
  words; its second round, 2026-11-17: Copy filled on the first card and outlined on the rest,
  1000px from I sent it on a laptop, and four lines a draft still 3350px of a phone).
  Why: five buttons a card read as five jobs, and three dates a card as none. Floated into
  the bubble's corner, Copy and the pencil bent a note's first lines round them, three words a
  line on a phone, under an indent that left it two thirds of the screen (the maintainer,
  2026-11-10: "the design needs to be smart and not super padded").
- More is for what is rare, a handful at most: their profile link, a call booked, they sent
  me a job, the referral, read their profile, Claude's ideas and notes. Never editing (the
  pencil), never the card's facts (its line), and no More on a card with nothing
  rare. Why: More became a drawer of everything, so nothing in it was found.
- The pencil opens a box under the draft, "What would you like changed?", as Something else
  does: room for a pasted message that grows with it, Shorter, Warmer and More formal filling
  it, one filled Ask Claude (Cmd or Ctrl+Enter) with the box's one gauge, and "Edit the words
  yourself", which makes the draft's own words the field (what Copy copies and I sent it logs).
  Why: a slight edit is the commonest change, and it was buried under More; then the pencil
  opened the words as a field with a one-line box under it, too short to paste into and with
  a gauge on every chip (the maintainer, 2026-11-05).
- A draft that fails a check with a clear fix (too long for the channel, a phrase that reads
  machine-written, asking them for a job, a rule of theirs) is fixed by Claude by itself: the
  engine finds it (`app_model.message_fix`) and the view queues the fix with no tap; the card
  says "Claude is fixing it: <why>" and offers the draft as ready only once it passes. Never a
  Fix it button. Tried twice and still failing, it says so, with the pencil to change it. A
  fact only the person knows is asked through the one rare question. Why: where there is
  clearly a recommended option, the app does it.
- A draft's facts are one quiet line under it, in one tone, each in a few words from the
  engine: its count only near the limit ("12 letters to spare", `count.short`), why it waits for their profile ("Waiting for
  their profile", `linkedin.reading.hold_short`, for where reading stands where the page is
  open: "Their profile is read next", "Reading their profile…" with the spinner in the app) and
  "Location not on record". What each means, in a sentence, is behind the line's one "?"
  (`linkedin.reading.hold`: "Claude reads it on your computer by itself, then rewrites this
  note", or "next time this page is open in the Claude app on your computer" on a phone or the
  web). Never a line a fact, and never an alert saying it again. A note held back on purpose
  (`hold_why`: people at the employer already wait, a hold on their record, Claude's own
  decision) keeps its reason on a line of its own, with its one way on. A first note waiting
  for its profile has no Copy; "Paste <name>'s profile" is the soft pill beside it where the
  page cannot read now, its gauge one note's rewrite (`app_alerts.paste_profile`), never a
  networking run's. Why: the line and an alert said the same twice, the paste read as "a lot of
  your allowance" (the maintainer, 2026-11-07), and five lines of different weights under one
  note did not read as one card (2026-11-09: "any better way to display"). (waiting-note and
  calm-card tests)
- Someone on hold (the engine's `on_hold`: a hold on their record, or Claude's own decision
  on the draft to them) is never in the list of people to act on. Everyone on hold is one
  group at the foot of the list, folded, titled with its count and the reason where they
  share one ("On hold: 2, waiting for a role to be posted", else "On hold: 3"), with Show.
  Inside, a card says "On hold" in its corner and why and until when in its one line, with
  no filled pill and They replied under More. A draft kept for them is folded away, with no
  Copy and no I sent it, and "Send it anyway" inside the fold is the one way on: it puts the
  card back in the list with the draft open. One who waits for a role has no draft at all:
  it is written for that role once it is posted, and they come back to the list by
  themselves, with "Draft the referral ask" as their step. Nobody on hold counts in "to
  send" or "need you", is a To do row, or is on the Brief. A search or a filter still finds
  them. Why: held notes sat among the people to act on with the draft open and a "Talking"
  state, so they read as waiting on the person (the maintainer, 2026-11-10). (on hold tests,
  `tests/test_the_on_hold_group_is_last_and_folded.py`)
- What wakes Claude carries its cost beside it (the gauge: "Draft my reply", "Ask Claude",
  "Draft the follow-up"; the pencil box's chips only fill it); what only the page does (I sent it, an edit in place,
  the trash) carries none, and wakes nothing. (`data-wakes` marks the first kind.)
- The header is its title and one short line, the one count of what is written to send ("7
  messages to send"; who needs you only when nothing is), with Find people and
  "Paste a message" (a message from someone not on the list) as soft pills beside it. What
  Claude is doing is the header's work pill and each card's own line, never a third line: while
  a people run goes, Find people steps aside, as Find jobs does on Jobs.
- Rarely, Claude cannot write a reply honestly without asking (their message is unclear, a
  claim it cannot ground). Then the card asks one question in its one soft grey box, in place
  of the draft until answered: the words it is about as a small quote, the question, and a tap
  to answer where one fits (yes or no, a choice), the work's own `needs`, drawn by the page's
  one shared renderer. The answer resumes that same reply, its line showing it. Why: asked
  where the reply is, never a thread of bubbles somewhere else.
- The trash keeps one place for putting anyone or anything away: the person's choices, and
  for an unsent first note "set this note aside" as well.

## The trash

- The word is trash, never bin, in everything a person reads: its label, its tips and
  its help. (the maintainer, 2026-11-05; the no-bin words test)

- One icon puts anything away: the trash, top right of every live card. Never an x. A draft made
  for someone ("Your CV for Tamsin") has it too, in its own words: "Not sending this to
  Tamsin?", its file kept either way. Why: on Ready to send it was the one live card with no
  trash (the screen review, 2026-11-18). (trash tests)
- Putting off is not putting away: every To do card that is put off (a dated reminder's
  Tomorrow or Next week, a week off) says "Later" with a clock in its corner, the word shown, a
  card about a person ("Send Tamsin your CV") too, whose choices about the person ("Not
  Tamsin?") are under its More; the trash stays where something goes (an interview not going
  ahead, a person's own card in Contacts). Why: one trash meant "later", "hide for a week" and
  "not this person" (the review, 2026-11-10), and a Send-CV card's trash in the corner where
  every other To do card has Later opened "Not <name>?" about the person who referred them (the
  screen review, 2026-11-18). (room test)
- One possible answer: done at once, with Undo. Several: a short sheet of buttons, one a
  choice, the one tapped done at once (never a choice and then a second button), and Undo
  putting every part back. (trash tests, design test)
- The choices: a job (not this role, the pay, the place, my field, no more from the employer;
  posted too long ago only where it was, closed only where it has); a draft (the same); a
  message (set it aside, or the person's choices); a person (hide this for a week where it is
  a To do row, let it go where they have not replied, don't contact, not that employer any
  more, in touch another way); an interview
  or an application (they said no, I withdrew, stopped waiting); a reminder in To do (hide it
  for a week, and "1 hidden this week: Show" at the end of To do brings it back, as "1 set
  aside: Show" does in Jobs); a booked call on Coming up (the call is off, one answer, its
  row gone at once). "I have applied" is under a job's More and on a draft's face,
  never in the trash as well.
- A trash sheet whose card has a box (a person, a message, a job, a draft, an interview) ends
  with **Something else**: the sheet closes and that card's box opens under it, its field
  focused, as Something else under More does; a person's trash in To do opens their box
  under that To do card, never a jump to Contacts (the maintainer, 2026-11-06). Why: none of the reasons fitted what was going on, and there was no
  way to say it in words (the maintainer, 2026-11-05). (trash something-else test)
- Tomorrow and Next week put a dated row off to that day in the engine: put off is never done.
  It leaves To do with "1 put off: Show" at its end, never under Done today nor in "x of N
  done", and its person's card in Contacts says "Put off until <day>" with nothing owed on its
  face. (reviewer's walk test)
- A reason that changes something says so when it is given ("Set aside. Fewer jobs outside
  your field from now on.").
- A card or a row the person has finished (binned, sent, answered, done, closed, no more
  messages) leaves its list at once, before Claude has caught up. Its Undo is in the toast
  while the toast is up, and on its own line only after ("11 closed: Show"): never both.

## Buttons, links and taps

- A card's actions are one row of pills, all one height, radius and padding, the same gap
  between them. The one next step (Draft this, See the draft, Copy, Send) is the filled pill:
  the accent fill with its own ink, semibold, once a screen (its first); every other card's
  next step is the soft pill in the semibold weight. Every other action beside it is the soft
  pill (the raised fill with no edge, its words in the ink at 600), and More is a soft pill too:
  one soft look, and in a sunk box (a question, a suggestion, a document well) the well's own
  button colour (`--well-btn`: white lifted by the card's shadow in the light, raised in the
  dark), never an outlined pill, "Add Power BI" and Dismiss as "Yes, I have" and No; on the clay
  Next of a sheet the card colour, lifted; on a tip, a pin offer and your resume's own card,
  which sit on the page in the track's colour, the chosen segment's thumb colour (the redesign's
  second round, 2026-11-17: "Add Power BI" kept an edge of its own, More vanished on your
  resume's card and "I sent it" was a muddy grey on the clay). The quiet look is its words alone, the raised fill under a pointer, never
  underlined. At
  most three before More: the next step and one or two others; rarer actions go under More,
  and a duplicate or a dead button goes. Why: text buttons beside pills read as clutter and
  as less tappable (the maintainer, 2026-11-05: "some things are just text buttons which
  makes it look quite cluttered"), and one filled pill a screen, with each card's next step
  in the semibold weight, says at a glance what to do.
  (action-row test, layout 7)
- **A menu closes once it is left, and the focus never falls to nothing.** A floating menu (a
  person's Update, a list's ⋯, a Coming up row's More) closes on Escape with the focus on its
  own button, when the focus moves on to something outside it, and on a tap beside it: left
  open, a row's menu covered the next row's ⋯, and Tab from its last item put the focus under
  it (WCAG 2.4.11). Choosing an item closes its menu and puts the focus on the menu's button
  before the item does anything, so a sheet the item opens hands the focus back there. Wherever
  the control that opened something is no longer drawn, the focus goes to the button of the
  menu, fold or More it is hidden in, else to its card, never to nothing (WCAG 2.4.3; the
  accessibility review of the redesign's second round, 2026-11-17). A menu's button and its
  items are in the Tab order in every engine, and a menu opened by a press on its button takes
  the focus there: Safari focuses neither a summary nor a button unless told, and left the
  focus on the screen's title (the everywhere check, 2026-11-17). A tap anywhere on a menu's or
  a More's button lands on the button itself, its glyph and words included: Safari starts Tab
  from the spot tapped, and from the ⋯ inside the button Option-Tab went nowhere at all (the
  everywhere check, Safari, 2026-11-17). (sheets-and-menus test)
- **On To do a card's face is its next step and one more**, then More for the rest: a way to
  where it lives ("Open in Coming up", "Open in Contacts"), Add to calendar, a time to send it,
  They replied beside a Done (the redesign's second round, 2026-11-17: "Choose the role · 15 min
  of Claude · Done · Open in Contacts" ran three lines on a phone, and "Read your prep | Add to
  calendar | More" was a wall of grey). An interview's Add to calendar leads its More there.
  A card is tagged by what it is: a thank-you is a "Thank-you", a message, never "Interview"
  (the UX review, 2026-11-17). Each card's title is a heading one level under what holds it
  (the screen's h2, a band's h3, an employer's h4), drawn as before (the accessibility review,
  2026-11-17: To do's titles were paragraphs a screen reader's heading list skipped).
  (action-row test, calm test)
- Before any action goes on a card, in this order: is it needed at all (if not, it goes)? Can
  the app do it by itself (then it does, and says so)? Can it merge with another (one
  control)? Only then, where it lives: the card (the next step and at most two others), the
  pencil, the trash's choices, or More (rare). A card's budget is one filled pill, two soft
  pills, the pencil, the trash, and the gauge where Claude wakes, in its own row: a grey box's
  answers (a question's Yes and No, a suggestion's two) answer the box and are not counted, so
  the card's next step and "I have applied" stay on its face (the maintainer, 2026-11-18: "why
  is i have applied hidden?"). A typical closed card says what it is in 30 words or fewer; one
  with a box asking something (an alert, a suggestion, a question) is open on that box and is
  not one of them, as a "Did you apply?" box never was (budget test, 2026-11-19). Past it, the row's others go under More; more means a step above
  was skipped. A draft's documents are each a row with its own download icon ("Download CV:
  <file>") beside its pencil: no "Get both files" on the card, and no "Open", which saved the
  file and opened nothing (the maintainer, 2026-11-18: "a simple symbol for each"). A copy,
  a download, an edit or a removal that only does that is its icon, its words its name: a
  form answer's and a note's Copy, a prep's code's Copy, Edit the brief's pencil, the Download
  of a resume made for a contact, a picture's Remove (the trash) in Chat's box. Settings gets no new option for it: a default that suits nearly everyone is the
  setting. (the maintainer, 2026-11-05: "we also don't want to clutter the page with buttons
  and options and configurations by doing this, so be very smart about it"; action-row test)
- **Stop Claude** is the one control that calls off Claude's work, wherever it shows: a card in
  Claude's work, a card's own work line, a reply or a change being written, a card's question,
  a group's line, the Chat's quick answer. A quiet pill, faintly red, labelled "Stop Claude"
  ("Stop Claude's work on <what>" to a screen reader), so it never reads as putting the job or
  the message away. A Cancel that only closes a box before anything is sent stays Cancel.
  (the maintainer, 2026-11-05: "Don't do it" and "Cancel" were ambiguous; Stop Claude test)
- A suggestion's way to say no is **Dismiss** ("Dismiss this suggestion"), never "No thanks",
  which read as calling something off. (the maintainer, 2026-11-05)
- The shared parts are drawn once and look the same wherever they are (the redesign's second
  round, 2026-11-17). A **segmented control** (`.segctl`, a view switch and a setting's short
  choice alike) is a track at radius 10 with 2px round its options, the chosen one the thumb
  colour lifted by the card's shadow with no edge, its words in the ink at 600, the others grey
  at 400, 36px tall with a mouse and 44 on touch, a count after its name ("To apply · 5"). Its
  track is the track colour (`--seg-track`: sunk in the light, raised in the dark), as is a tip,
  a pin offer and your resume's own card on the page: a sunk track vanished into the dark page
  and "Applied" floated as loose words beside a lone thumb (the redesign's second round,
  2026-11-17). A **search** is a field at radius 10 with its magnifier inside at the left, 40px
  tall (44 on touch), never a capsule. **Filter** is a soft button with the sliders, its count of
  filters on a small clay badge. The **"?"** is one 20px i in a circle in the quiet grey, no ring
  of its own, 4px after the last word, the raised fill under a pointer, a 44px target on touch.
  A **fold** (`.band-more`, `.disclose`) is a quiet row, its words at 14/600 in the ink, a 16px
  chevron pointing right while folded and down once open, as a Settings row's is, 44px tall on
  touch. Every fold draws that one chevron, after its words: a card's "Why" and "Details", a
  note's "Show all", "Since your last brief", "How the app runs", Progress's "Each week", LinkedIn's
  "How to get it" and "2 jobs to confirm", and a row that opens a page (Your profile, Help, a
  card's rows) draws it in the quiet grey, never a thin "›" beside it; a line that only names what is under it (a note's
  "Reply · LinkedIn" while the note shows) has none (the redesign's second round, 2026-11-17:
  some pointed down while shut, one up while open, a 10px one beside 16px ones, and a lopsided
  tick read as "confirmed"; disclosure tests). A **section's header** (`.group`) is a small label, 13/18 at 600 in the quiet grey, 32px
  from the group before it and 8 to what it heads. The **way back** (`backBtn`) is a chevron and
  the place's name at 15/600 in the ink, never underlined, above the title on a phone and a
  computer: Your profile goes back to Settings, Progress to the Brief, a card's sheet to where it
  was opened. A **kind** is a neutral 28px tile, its icon grey: four hues said nothing the word
  beside it did not. (design language test, colours test, layout promises)
- Underlined text is only a link inside a sentence ("3 more: Show them", a name in a line),
  never a control in a row of actions, nor a control standing on its own: a tip's Got it,
  Add all to your calendar, Add the time, the work panel's Hide, its sheet's Close and Your
  profile's Change are soft pills, on a computer a tip's drawn to its own line's height (the review, 2026-11-10). A
  name standing alone (an employer, a person heading a sheet) is the ink at 600, underlined only
  under a pointer; a link inside a sentence is the ink, underlined in the control edge. (action-row
  test, room test)
- More holds only what is genuinely rare for that card: five at most, a short list grouped by
  kind with no long explanations. Never an action people use often, never a pencil or a way to
  edit, never a fact that belongs on the card's line of facts or its "?"; a card with nothing
  rare has no More, and anything nobody uses goes. (the maintainer, 2026-11-05: "shouldn't More
  be for genuine additional features, not just burying EVERYTHING under there"; action-row test)
- More's toggle stays in its row beside the card's other pills, open or shut, and its panel
  opens under the row, on every card. Where the row is too wide for its line, the pill before
  More goes down to the next line with it, never More alone (`moreFit`; under "Practise 3
  questions" and "Read your prep" on a phone, the screen review, 2026-11-11). A gauge is one
  with its button: a row wraps between a button with its gauge and the next pill, never between
  the two, the button going down with a gauge that would start a line, and with a gauge before
  More the pair goes down with it; where the pair fills a line by itself, More takes the next
  line by itself, the one place More stands alone ("6 min of Claude" went down with More, under
  the "Prepare me" it belonged to, the redesign's second round, 2026-11-17; calm test, overlap
  test: alone). On a phone the pair keeps one line wherever it is (every row of pills, the
  Brief's Today, a sheet): a button that wakes Claude is drawn at the phone's 12px a side with
  its gauge 6px from it at 420px and under; Jobs' and Contacts' header put Find jobs (Find
  people) and its gauge on a row of their own, the other buttons on the row under them; Coming
  up's step (Prepare me) is a row of the card's own, from under the time; Jobs' header on a
  phone is two rows under its line: Find jobs and its gauge, then "Add a job you found" with when
  it searched beside it; "Your CV" is a link at the end of the line itself, so the general resume
  stays one tap from every Jobs tab (the maintainer, 2026-10-31: "it's hidden atm") at no row's
  cost (with a search running, "Finding jobs" and "Add a job you found" fill a phone's row, and a
  third pill put the first job past the first screen's promise, layout test 1);
  and a To do card's
  Done, where on its line it would stand alone under its next step and that step's gauge, goes
  under More. In a narrow Brief panel (Today's card, the Jobs panel's foot) the gauge's words
  wrap beside the button, and the button's own words only where even then the pair would not
  fit; in a short window the Brief's Find jobs gives way first, its gauge with it, to the Jobs
  screen where it leads. Why: "38 min of Claude" alone under "Find jobs · Add a job · Your CV" read as the
  cost of all three, and Done stood alone under "Draft the follow-up · 2 min of Claude" (the
  redesign's second round, 2026-11-17; gauge test: phone). Its buttons are one row of pills that wraps only at the
  panel's width, never a line a kind; a note or a link in a sentence follows them. Why: opened
  inside the row it took the whole width and dropped below "I sent it", and a row a kind left
  one button alone on a line (the maintainer, 2026-11-05). (More test)
- The last thing under every live card's More is **Something else**: it opens a box right
  under that card ("Anything else about Juno at Lark?", Ask Claude, Cancel), and what is sent
  goes to Claude as work about that card, in the card's own thread (`talk/card-<kind>-<id>`,
  `args.about`), never in the Chat. The question and Claude's answer show under the card, the
  work line between (Saved, Waiting its turn, Claude is on it, Cancel); a finished exchange stays two days
  with Ask more and Hide, then folds away. It is the way to ask or tell Claude anything the
  card's buttons do not cover, so it is not counted in More's five and carries no gauge: the
  box's Ask Claude does. Under the answer, the one or two next steps it made, read from the
  records and never from its words (a draft it wrote or changed, with that draft's own Copy
  and I sent it, which says "Sent" once sent), none for an answer that only explained; the
  names of the card's people in the answer open them. A long exchange shows its latest,
  "Earlier (N)" opening the rest in place in a box that scrolls inside itself; a long answer
  is clipped with Show all, a day-old one to its first line; a hidden or folded exchange
  leaves "Claude answered 5 Nov · Show". The box keeps its own hairline, so it stays apart
  from a hovered card. A change asked with the pencil is one soft grey block under the draft:
  "You asked" and the words, two lines with Show all, then its state with Stop Claude beside
  its words, never at the card's far edge; "New version" only once the new words are on the
  card. Words in one note's box about every note waiting for a profile, or naming the others,
  are done for them all (`tweak.about_others`: each put on the page's reading list), this note
  is left as it was, and the block says so at once (2026-11-09). Why: everything opening the Chat clogged it with tasks, and an answer
  belongs where its question was asked (the maintainer, 2026-11-05: "it opens a text box UNDER
  THAT PARTICULAR THING IM QUERYING ... and then the response shows underneath"; More test)
- The same box serves an ask that belongs to a place rather than a card (`PLACES`): Paste a
  message under Contacts' header, an interview not on the list under Coming up's, Something looks wrong
  under Settings (no popup first; the makers' link quiet under its box), Tidy these up under Your rules, Bring them back on
  its own row. The Chat keeps only what is a conversation or needs pictures: setting up, a
  practice interview, screenshots, and how the page works. (the maintainer, 2026-11-05: "quite
  a few places in the app which unecessarily go to chat and could be done inline")
- A draft whose words send the resume ("resume attached", "here's my resume") carries the
  file under it, "Goes with it: Your resume (PDF)", saved in a tap to attach; the engine's
  `sends` says which (the maintainer, 2026-11-05: "it would be great if the actual document
  was linked there").
- Every control that wakes Claude carries the gauge beside it, wherever it is offered (the
  Brief's Find jobs as Jobs', Contacts' Find people: gauge test, the same run's button): the same bars, size and place,
  with its minutes shown as Claude's ("2 min of Claude": a bare "38 min" beside Find jobs read
  as a wait, the review, 2026-11-10), and under the pointer it says it in words that can be
  hovered and go with Escape, read aloud with the gauge, with no keyboard stop of their own
  (WCAG 1.4.13, the accessibility review, 2026-11-17), in one line ("About 3 minutes of
  Claude's time, from your Claude allowance"). A control that only runs code (marking sent, a
  date, the trash, a word changed in place) has none, so what is free can be seen. The minutes
  are the engine's, from this copy's own finished work of that kind and size where it has any,
  and a button that starts several says the time for all of them. A lesser choice says its
  own: "Draft the CV only" its CV-only drafts' time, else the draft's stages without the
  employer research it never runs (the screen review, 2026-11-11: it said the CV and letter's 9
  minutes). (the maintainer,
  2026-11-05: the gauge "is meant to deter someone from spending tokens unnecessarily")
- Text on a pill reads at 4.5:1 in both looks, and a soft pill is told by its fill and its
  words, with no edge: WCAG 1.4.11 asks no edge of a button its words name, and an edge of its
  own made a second, outlined family (the redesign's second round, 2026-11-17). A chosen or
  pressed state is never its fill alone: the chosen place in the side menu and the phone's
  chosen tab each carry a ring that reaches 3:1 (the accessibility review, 2026-11-17), and the
  chosen segment is told by its words as well as its thumb, in the ink at 600 against the
  others' grey at 400, with no edge (an edge of its own read as a second, outlined family, the
  redesign's second round, 2026-11-17), forced colours drawing it in Highlight; every control
  shows its focus ring. Words on the soft accent (an answer's box,
  your own message in a chat) are in the ink, as they were when the muted grey was 3.56:1 there
  in the dark (2026-11-11).
  Every word on every screen is checked in both looks (overlap test: faint). (colour tests, layout 14)
- On a phone everything is drawn at the page's own size with a full-size tap area (44px), and
  hover styles apply only on devices that hover, so nothing needs two taps. A phone's density
  comes from padding, never from shrinking type: a card's edge 12px, a row of pills 8px apart
  with 12px either side of a pill's words, a To do card's Later or trash in its corner, and the
  words to send in the body's size, a one-line setting a 44px row. Why: drawn at 85% a phone's body was 12.8px and its small
  words 11.2px in grey (the review, 2026-11-10); "1 job posting per screen" (the maintainer,
  2026-10-29) is answered by the padding. (room test, target probe) A switch or a checkbox is reached
  through its whole row, its label. (target probe, layout 14) A target's size is its own rule,
  never its words' size: a control showing only a count or an icon is 44px wide, and a box to
  type in 44px tall however many lines its hint takes (Chat's box on a phone is 54px around one
  line, as it was beside its picture button). Why: the header's work pill with its count alone was 41px wide in a Mac's
  type, and Chat's box, its hint one line in Windows' type, 40px tall (Everywhere, 2026-11-17;
  target probe, work pill test, chat box test).
- On a computer every control is at least 24px each way where it is reached (WCAG 2.2, 2.5.8),
  at any of the page's sizes: a small one keeps its drawn look and reaches the rest through its
  `::after`; a row that is a link, and a fold's heading, are that tall; a setting's pill is its
  label's target, the whole pill. A text link inside a sentence keeps its line, as WCAG lets
  it. Why: the "?" was 20px, a tip's Got it 19px, a pencil 22px, "Show all" 13px and a
  setting's words 18px of its 36px pill (the screen review, 2026-11-11). (overlap test: small)
- Three sizes: Smaller, Standard (the default), Larger, Smaller and Larger each drawn in the
  size it sets, the control keeping its height and targets. On a computer Standard is 14px,
  the size Claude's own app uses, Smaller 92% and Larger 107%; on a phone Standard is 15px,
  Smaller the old 85% and Larger 108%. Each step is small: the redesign drew a computer at
  15px and Larger at 16.5px, a fifth bigger than before it (the maintainer, 2026-11-18:
  "standard is defo too big, and large is just fucking huge"). (the maintainer, 4.12;
  settings fold test, size test)
- A control's name starts with the words it shows (WCAG 2.5.3, Label in Name), whatever it
  adds after them: "Take it off: Careers fair", "They sent me a job: Juno", "Show all: the paid
  LinkedIn message to Bea", "Latest: go to the latest message"; a row that shows its name says
  it first, its ring's fit after it. A speech user says the words they see. Why: "Take it off"
  was named "Take off: ...", a "More" "Show all of ...", and "Latest" "Go to the latest message"
  (the accessibility review of the redesign's second round, 2026-11-17). (design-language test:
  every screen and every card's sheet, with each fold and menu open)

## Colour, type and space

- A state is never its colour alone (WCAG 1.4.1): the header's dot, labelled "Claude" at the
  header's right, is filled when connected and a ring while it waits, grey while it connects and
  amber while Claude is not listening; offline, read only and stopped are said in words on the
  line under the header. (room test)
- Colours are the tokens in `palettes.py`, never a raw value. Light: warm near-white paper and
  white cards, the filled button the text colour with white on it. Dark: warm near-black, a card
  a step lighter. Clay means it is the person's move and nothing else: "Needs your answer",
  "Your turn", "Ready to do", "Ready to send", "Follow-up ready" and an application not sent yet
  are clay chips (the soft clay with clay words, app.js `moveTone`),
  never the late amber or the running blue; blue is for work in progress and for focus. A day
  away ("In 3 days", "Tomorrow") is one neutral capsule wherever it is said, and the Brief's week
  strip draws a day's dots in the clay ink (the redesign's second round, 2026-11-17: "In 3 days"
  was blue on an employer's card and grey on To do, and the strip's dots blue). Behind a
  sheet the page steps back under the scrim, a warm near-black at 45% in both looks. (colour
  tests)
- A character count is said only within 30 letters of its limit or over it, as what is left
  ("12 letters to spare", "5 letters over"), and always while the words are being changed: on
  every note "205/300" said nothing a person could use (the redesign's second round,
  2026-11-17). It is the quiet grey while within its limit and red over it; amber only while
  the words are being changed and are in the last twentieth of the limit, where an edit could
  take them over (`app_model.count_of`, `near_at`). One rule for every count of a message: a
  draft, a reply, the pencil's field and "I changed it first". Why: 291 of 300 in amber read as
  a warning about a note that was fine (the maintainer, 2026-11-07). (waiting-note tests)
- Spacing keeps to 0, 2, 4, 8, 12, 16, 20, 24, 32 and 44 pixels; a first screen keeps to
  seven type styles, three weights and three tones. (layout 10, 11)

## Moving parts

- Running work turns a small spinner and sweeps its bar; waiting work breathes; an update is a
  moving line under the header. Reduced motion stills all of it. (motion test)
- Work says where it stands in words: running, Next, Waiting its turn, Not sent yet, Waking Claude,
  Sent, No answer yet, Waiting for Claude (with when it was asked), in the same chat. Work
  sent to a chat that is up says "Starting in a moment" for half a minute at most; not taken by
  then, it is "Waiting for Claude, asked at 10:42" with no clock running ("Changing it next ·
  starting in a moment · 1m 53s", the maintainer, 2026-11-09). "Claude
  is on it" only for work Claude has begun; a step's clock only from a few seconds in, and
  none where the work counts its own progress. The top pill names the one thing running.
  Work waiting its turn behind the big jobs stays "Waiting its turn" however long it waits ("In line" left people asking what it meant, the maintainer, 2026-11-06), and drafts
  written together show their batch's progress and one Stop. The chat's line under a message
  is the same words as its card. (what-reaches-Claude tests)
- A tap's write has the Chat's own limit, 20 seconds: past a few seconds its card says
  "Saving…", and one not saved is undone on its card at once, said in its toast while it is
  up and then on its card, in words that name what to tap ("Not saved. Tap I sent it again.")
  with Try again. Why: a store that never answered left "I sent it" gone from its card with
  nothing said (the maintainer, 2026-11-05). (send-tap test)
- What the page says aloud (its polite line and its urgent one) and its toasts are in the top
  open sheet while a sheet is open, and on the page once none is. A sheet makes the rest of the
  page out of reach: inside a person's card "No longer waiting for Tamsin" was said to no one and
  its Undo could not be reached (WCAG 4.1.3 and 2.1.1; the accessibility review of the
  redesign's second round, 2026-11-17). (sheets-and-menus test)
- A tap is "Saved" once written and "Done" once Claude's receipt says so. Saved says what it
  waits for and where it shows: "Claude makes the change next, and this line says Done when it
  has", what it waits behind ("after “Reply to Juno”", light work running in the chat that
  answers the page), or that Claude's helper is not answering. A tap that is work for Claude
  (the LinkedIn download) links to its card in Claude's work, which says the same ("Next,
  after ..."). One Claude could not do says why in Claude's own words ("changed since you saw
  it" only when it did), with the field to give what it needs, on its card and as a To do
  card. (what-reaches-Claude tests, spaces-its-settings test)
- A live update redraws only the card, panel or row that changed: the rest stays as it was
  drawn, so a phone scrolling fast never meets a blank page. (spaces-its-settings test)
- A control on a card that starts work (an answer, a date, Send) never leaves the person
  wondering, and every page helper uses the one work-state drawing (Claude's work cards),
  never a second one: (1) the tap shows at once on that card ("Saved: in line, after ...",
  "Waking Claude", "Claude is on it: <step>" with the spinner, a clock only after a few
  seconds); (2) "Done" only once the result is on that card in the same redraw, and
  "Finished: putting it on your page" while it is not yet, without a reload; (3) one quiet
  Cancel on whatever is queued or running: queued goes at once, running says "Stopping" then
  "Stopped", and what the person gave is kept; (4) only that card redraws, nothing jumps,
  reduced motion is respected, and it reads the same after a reload; (5) a failure says why,
  with Try again. (answers test, what-reaches-Claude tests)

## Asking the person

- Work asks the person something mid-way only when it cannot be finished honestly without
  them: an unclear or ungrounded claim, a missing fact, two readings of their message. Never
  for a preference a default answers. One question a card at a time, never a thread of
  bubbles. (the maintainer, 2026-11-05: "only if it's absolutely necessary"; answers test)
- The one shape, wherever it is asked: `needs: {question, about, work, answer: {kind,
  choices, min, max, key, label, time}}`. `question` is one plain sentence; `about` the exact
  words of the draft or of their message it concerns, shown quoted in a small block;
  `work` the id of the work it resumes; `answer.kind` one of `yesno`, `choice`, `date`,
  `time`, `number`, `scale` or `text`; `choices` two to six `{value, label}` for a choice;
  `min` and `max` for a number or a scale; `time`, on a date, the key its time goes under
  where one is needed. Text only when nothing else fits. A work item stopped for the person
  carries it (`app.py done --question ... --about ... --answer <kind>`), and so may any item
  a card draws; a tap the engine refused carries the same kinds as its receipt's `ask`
  `{key, label, kind, choices, time}`.
- The card shows it in its one soft grey box: the quote, the question, and the control that
  fits (a row of chips for a few choices, Yes and No, a date picker with the time beside it
  where one is needed, a slider for a scale, a number field, a line of text only when nothing
  else fits). The answer goes straight to the engine and resumes that same work, which shows
  its progress as above. Never "Say it in Chat" for something a control can answer; Chat is
  for conversation. (answers test)

## Words and settings

- Plain words: no git, branch, command or config, no file names, no ids. A thing is called
  what a person calls it: a "Paid LinkedIn message", never LinkedIn's "InMail"; "When your brief
  arrives", never "When it comes"; "Add a date" on the Brief's Coming up; "Set a time to send"
  for the messages' time in the calendar (the UX review, 2026-11-17). (calm test)
- One date a card, said one way: a day gone by as "12 Sept", a day ahead with its weekday. A
  card about someone shows the day they wrote (or you did); its corner says only "Overdue".
  What someone asked for leads the card, and its button does it ("Make a CV for Juno").
- Where a person stands, what is owed, who the person's own rules keep back and every count
  of them are the engine's one answer (`app_model.standing`): the page renders them and never
  works them out again. A message that breaks the person's rules is never offered as ready.
- Counts agree: a tab, a summary and a badge count the same things, and they count cards:
  To do's badge is its late or due-today cards, a checklist card is one with its own "2 of 8
  done", and a button that starts several says the time for all of them. Counting a checklist
  of 25 people as 25 made a calm screen read as an emergency (the UX review, 2026-11-05).
  To do says how far today has gone ("3 of 9 done today") and, once nothing is left, that it
  is all done and what comes next.
- Nothing asks what a default answers. A choice becomes a setting only where people really
  differ, and work goes where it can run without anyone choosing (one chat answers the page;
  only the brief needs the cloud). (place and routing tests)
- An opened setting reads across a wide panel: its words on the left, its buttons at the right
  edge under the row's own value, and a tap's line under both with its Undo at the right; on a
  phone the buttons follow the words. The page's own address is the one row whose words take
  the whole width, its Copy link under it at the right edge: beside the button its 36-letter id
  had 291 to 327px of a two-column Settings and was 327px long (Everywhere, 2026-11-17;
  settings link test). One way to do each thing in it. A short single choice is
  a segmented control (a sunk track, the one chosen raised on it), still a radio group, that
  wraps on a phone; a choice with more to say under each is a list of option rows; a setting
  that is on or off is a switch, its state its knob's place as well as its colour. On a phone a
  row's value goes under its name, at its left edge. Why: capsules with dots and ticked clay
  squares read as a form, and values wrapped right-aligned into ragged columns (the redesign,
  2026-11-16). (spaces-its-settings test)
- File names (Settings > You) is the one place a file name is shown: its value is an example
  from the person's own name and latest employer, and each choice shows its own, the one
  recommended for their country marked. It names only the copies they download and send; the
  files Claude keeps keep theirs. Default: the person, the employer, then the document, the
  word by their market (docpaths.FILE_NAME_PRESETS). (file names test)
- Many of one kind in Settings are one row that opens them, never a row each: "Employers
  you've turned down (N)" with what they left out, each name with its small trash; what Claude
  learned has one home, the row "Learned from you" in Your rules, grouped by area, a rule a line
  with its day small at the end. Why one row: "Learned from you" in Your rules and "What you
  have taught it" under Your data were the same rules twice (the redesign, 2026-11-16). A long section (Your rules, Kinds of job you hid, each area
  of what it learned, What's new) shows its first few with "Show all" or "Show more". Advanced,
  folded, holds only what can slow things down or use more of the Claude allowance, and says so
  in one line; everything harmless lives where it belongs (Look, This device). A reason is said
  in the person's voice ("You cleared these"), never the engine's. (the maintainer, 4.12;
  settings fold test)
- Your profile reads as Settings does: each part (Still to fill in, Experience, Skills,
  Education, Certificates) a small label with its one way to add or change at its right
  ("Add a past job", "Change skills", "Change"), over one card of rows. A past job is a row that opens
  its sheet, its title and employer on one line cut short with an ellipsis, its dates, place and
  what Claude has on it a quiet line under, wrapping where it must, never cut short (on a phone
  "4 poi..." cut the line that is the row's point), and a chevron; taking it off is the last thing in its
  sheet, never a trash beside a Change on its row. In two columns, Still to fill in leads the
  first and Experience the second, from the top, the other parts under what to fill in, so the
  page reads what to fill in, then experience, then the rest (at 1970px Education stood beside
  Still to fill in, read before Experience; the screen review, 2026-11-18). Why: beside "Change" and a trash, "Senior
  Operations Analyst at Brindle & Hart Logistics" ran to six lines on a phone, and Your profile
  was cards where Settings was rows (the redesign's second round, 2026-11-17). (name cards test)
- A row's value says how the setting stands, never what to do: "Only in the Claude app", never
  "Open in the Claude app", which read as an instruction beside "Let Claude read LinkedIn
  profiles" (the screen review, 2026-11-18).
- Each setting has one home in Settings. Where a setting also has a control elsewhere (the
  Brief's bell, a break from To do), both open the same sheet and can never disagree.
- Every control does something visible (the sweep test taps all of them) and every action
  reaches the engine and is applied (the round-trip tests).

## Before a change ships

Run the browser tests, then look at the screen you changed on a phone and on a laptop, in
light and dark. A rule here that a change needs to break is changed here first, with its test.
No words are drawn over other words or over a button, on any screen or view, at a phone's, a
tablet's or a laptop's width: the harness measures every line and every drawn control, and an
overlap meant to be there is named in the test with why (overlap test, on the sample and on its
extremes: two zones, long names). Why: a two-zone time ran over a row's words for a release and
only a person saw it (2026-11-11). The same run reads every screen and view, Settings with its
rows open, Claude's work, an application's page and the live prep, at 390, 768, 1280 and 1600
wide in both looks, for words crushed or broken, words cut off with nothing to say so, a dot
starting or ending a line, a control under 24px on a computer, More or a row's trash alone on
its line, words too faint, a chart's numbers piled up and a day written 2026-10-20; an
exception is named in the test with why (`DRAWN_ALLOW`).
