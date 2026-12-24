# Notes for the next builder

Written at the release of 4.22.1 (2026-12-24) by the builder. This is background, never a
list of work: a builder starts only from the maintainer's notes (MAINTAINING.md, "Builder").

4.22.1: the page's new database tools (issue 396). Cloud chats lost ArtifactData and
ArtifactComments for the claude-artifacts server (db_query, db_write_files, read_comments,
resolve_comment). A read saved with `as_file` is one JSON-lines file of the tool's naming;
`page_db.take_exports` lays it out as a dump, and `page_db.NEW_TOOLS` is the one translation
every start and brief prints. The ~60 printed steps still name ArtifactData first.

## Not tested at this release
- The export format was checked on a throwaway page in a cloud chat only; a chat on a
  computer was not tried with the new tools.
- No real brief or wake ran end to end on the new tools after the change.
- Batches still go out as ArtifactData files; the chat builds each db_write_files call itself.
