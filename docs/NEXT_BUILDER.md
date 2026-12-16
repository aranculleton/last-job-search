# Notes for the next builder

Written at the release of 4.21.0 (2026-12-16) by the builder. This is background, never a
list of work: a builder starts only from the maintainer's notes (MAINTAINING.md, "Builder").

4.21.0: a person's computer needs one chat (its own); "Computer link" is made only on demand.

## Not tested at this release
- No real computer took the one-chat change: the setup chat becoming the computer's own chat,
  its rename retries and its archiving of finished chats were tested only with fakes. Whether
  a desktop chat can see chats the cloud started on it is not documented.
- An existing "Computer link" chat cannot be archived by the app (an approved chat refuses
  any request but the owner's trusted device); the page asks the person once instead.
- Six LinkedIn help pages on two surfaces entries could not be confirmed by a web search;
  their verified_against says so. Seven non-Claude pages the watch lists are unreachable here.
- The maintainer's copy: two of its own tests still fail on master (a duplicate contact and
  the sponsorship statement), set aside and brought in line by its own-tests improvement.
