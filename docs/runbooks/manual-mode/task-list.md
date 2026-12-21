LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine task list

From frontmatter only: open items by default (`--state closed|all`), optionally filtered by
`--pri` or `--label`. Sort by tier (NOW, NEXT, LATER, SOMEDAY, HOLD), then prefix alphabetically (ASK
before T), then number. One line each: pri and id each padded to 7 characters, the title, then
`  (closed <key>)` and `  [deps: a, b]` where they apply, the deps being the open ones only. No match prints `no matching items`.

**Why:** the board view comes from the records, never the other way round (FRAMEWORK's board size 2: one file per item). Reading
frontmatter only keeps it cheap.
