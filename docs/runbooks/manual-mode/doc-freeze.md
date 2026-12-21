LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-doc.md](about-doc.md) first.

### context-engine doc freeze

1. Find the doc's liveness declaration as G-D4 reads it (FRAMEWORK §8.3): the topmost line in its
   first `liveness_lines` lines (10 by default) that opens a block (the file's first line, or one
   after a blank line, a heading or the frontmatter) and is led, after a blockquote's `>` and
   emphasis, by LIVING, ACTIVE-PLAN or FROZEN, or by `ARCHIVED <date>`; or a frontmatter
   `liveness:` key. Stop if it is already FROZEN: nothing to do. Stop if `[guards]
   liveness_given` names the doc: its opening lines are not this repo's to edit. If it declares
   nothing, "that line" below is the line after its title, when the first non-blank line after
   any frontmatter is a `# ` title (past the blank line that follows the title, when a line
   follows that blank); else the line first after the frontmatter; else its first line. Stop if
   the FROZEN line would then fall outside the first `liveness_lines` lines, where G-D4 does not
   read it (the engine refuses): put it within them instead, or raise `[guards] liveness_lines`.
   If the declaration is a frontmatter key, set it to `FROZEN` and say when and why in the body.
2. Right above that line, insert `FROZEN <today, YYYY-MM-DD> (session <key>): <why>` and one
   blank line, in the doc's own line endings; wrap the FROZEN line at 100 characters. With no
   `--note`, the why of an ACTIVE-PLAN doc that names board items is `<their ids> closed; below,
   the plan as it stood`. Change nothing else.
3. Log one op line (§ What every write does). Not a milestone: the next commit carries it, the
   close's commit when it is done just before `task close`.

**Why:** an ACTIVE-PLAN doc freezes when its item closes (FRAMEWORK §6.7, §7.2), and a frozen doc
is provenance that nobody keeps current. The FROZEN line goes above the old declaration, not over
it: the topmost declaration is the one G-D4 counts, and the old line stays as part of the record
of what the doc was. `task close` refuses to close the last open item a plan names until the plan
is frozen (§ task close), so G-D4 is never red between a close and its freeze.
