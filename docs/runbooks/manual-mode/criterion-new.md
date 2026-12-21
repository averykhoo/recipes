LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-criterion.md](about-criterion.md) first.

### context-engine criterion new

1. Choose the table: a table of the criteria file whose header's first column is `id` and which has
   a `status` column and a source column (`from`, `story` or `source`). With several, the one under
   the heading you name; the engine refuses to guess. With none there, write the heading, the
   table's header row and its `|---|` line yourself first: the operation writes rows only.
2. Choose the id: the next number of the rows' series (`AC-n`; `AC` when there are no rows), above
   every row of the file and every id a `criterion.new` op line created, so an id is never handed
   out twice (P3), even after a row was deleted. Sessions drafting at once in separate worktrees do
   not see each other's rows: take ids from a block handed out for the purpose and pass `--id`.
   A given id keeps the rows' prefix (any prefix while there are no rows): a second prefix leaves
   the next id unclear, so the engine refuses one. G-D2 and the duplicate-row check (G-T1, G-T2,
   G-T6) red a clash once the work is merged.
3. Check what the row will say, as the guards will read it. Its source names at least one story or
   decision that exists (G-T6). Its status is `planned`, `tested`, `manual`, `deviates` or `retired`.
   `tested` or `manual` only once a test or driver claims the id under `[guards] tests` (the
   `[guards] claim` pattern; G-T2), and that test has been seen red with the behaviour broken (P7).
   Each cell is one line, with no `|` unless escaped as `\|`, and no trailing backslash.
4. Add the row directly after the table's last row, in that row's line ending, as
   `| <id> | <criterion> | <from> | <status> |` in the table's own column order, every other cell
   empty; a `Claimed by` column gets the claiming file when the row is `tested` or `manual`.
5. Log one op line (§ What every write does).

**Why:** intake step 3 drafts the criteria (FRAMEWORK §6.2); a draft written by hand into a table
others edit by hand is where a reflowed row, a reused id or an unread row creeps in. One row only,
and each check the same one lint makes at rest, so a write never stores what the gate then fails.
Rows only, because where a new section goes and what it is called are choices for the writer.
