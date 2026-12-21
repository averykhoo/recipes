LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-criterion.md](about-criterion.md) first.

### context-engine criterion set

1. Find the one row the id leads, in a criteria table (step 1 above). An id leading two rows is
   resolved first: the later row takes the next free id.
2. Rewrite only the cells you change: status, criterion or from. Each changed cell becomes
   ` <value> `, but the last cell of a row with no closing pipe becomes ` <value>` (the row's
   trailing spaces stay after it); every other cell keeps its bytes (spacing, emphasis, an escaped `\|`, a missing
   closing pipe), and the row keeps its line ending. A status is compared as lint reads it
   (`**Planned**` is already `planned`), so nothing is rewritten just to drop formatting.
3. Make the checks of § criterion new step 3 on the values that change. Moving a row to `tested`
   or `manual` fills a `Claimed by` column with the claiming file.
4. Log one op line naming the columns changed.

**Why:** a criteria census (FRAMEWORK §6.2 step 6) rewrites and retires criteria, and a criterion
becomes `tested` once its claiming test was seen red (P7). Writing those cells and nothing else keeps
the diff to the change. `tested` is refused without a claim because lint would red it at once.
Not checked by either operation, nor by lint: that a `retired` row names the decision that
retired it, a `deviates` row its deviation entry, and that a story marked `sign-off: required`
keeps its criteria `planned` (FRAMEWORK §3.3).
