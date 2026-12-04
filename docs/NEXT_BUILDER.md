# Notes for the next builder

Written at the release of 4.19.1 (2026-12-04) by the builder. This is background, never a
list of work: a builder starts only from the maintainer's notes (MAINTAINING.md, "Builder").

## Since the last release
- A page republished many times filled to the 511-file limit and every republish was refused
  (issue 379). profile/app.json now keeps `left` (files the page holds and no longer loads);
  past PAGE_FILES_SAFE, or with no `left` (every older record), the page's list is read first.

## Not tested at this release
- The removal publishes (up to GONE_MAX nulls each) were checked against the plan only; no
  real page has yet been cleared with them, and whether nulls count toward a publish's 255.
- The maintainer's copy holds 3 own tests out of line with 4.19.0 (writing, networking); its
  own-tests improvement brings them in line by itself.
