# Notes for the next builder

Written at the release of 4.19.0 (2026-12-03) by the builder. This is background, never a
list of work: a builder starts only from the maintainer's notes (MAINTAINING.md, "Builder").

## Decided this version
- The weekly run releases by itself in whichever chat it fires, the version builder's included;
  a builder that skipped it on "nothing is released until I say" was wrong (2026-12-03).
- Chats in a copy never file app bugs or attach the app: they hold them in handoff/app_bugs/,
  and the builder's twice-daily check and weekly run file them (`app_bug.py collect <copy>`).

## Not tested at this release
- The page's new lines (both clocks, the coach button, no read-aloud prep) were drawn in the
  sample page by one helper only; the others checked them in node with fakes.
- The coach chat has never been started for a real round.
- `collect` ran once for real (one bug filed); it builds the copy's denylist from a fresh clone
  when the gate's own list is stale, which takes a few minutes.
