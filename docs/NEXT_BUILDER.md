# Notes for the next builder

Written at the release of 4.19.0 (2026-12-03) by the builder. This is background, never a
list of work: a builder starts only from the maintainer's notes (MAINTAINING.md, "Builder").

## Since the last release
- The weekly run now releases by itself in any chat, and copies' chats hold app bugs for the
  builder's `app_bug.py collect` (MAINTAINING.md, "Releasing" and "Bugs from the maintainer's copy").

## Not tested at this release
- The page's new lines (both clocks, the coach button, no read-aloud prep) were drawn in the
  sample page by one helper only; the others checked them in node with fakes.
- The coach chat has never been started for a real round; `collect` ran once for real.
