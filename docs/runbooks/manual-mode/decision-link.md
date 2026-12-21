LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision link

Add `<target>` to one link field of a decision. `--rel` names the field; without it, a board
item's id goes to `tasks` and anything with `::` or `/` to `code`; a decision needs
`--rel relaxes` for one this decision narrows (which also adds this decision to the other's
`narrowed_by`) or `--rel refs` for one it only relates to; one it replaces is § context-engine
decision supersede. Check the target
first: a record id must exist; a criterion id must be a row (`| AC-n |`) of the criteria file
`[working] criteria` names; any other id is refused; a `code` path must be written from the
repo root with `/` (no `\`, no `..`, no leading `/` or drive), name a file (not a directory or
the root) that exists with its exact case, and every dotted part of its symbol must be
non-empty and appear in the file. A target already in the
field is a no-op: stop.

**Why:** `why()` answers from these links, so a link to something that does not exist answers
wrongly. Existence is checked when the link is written; G-T3 fails a current decision's link
that later stops resolving: move it with § context-engine decision relink, and do not
hand-edit `code:`.
