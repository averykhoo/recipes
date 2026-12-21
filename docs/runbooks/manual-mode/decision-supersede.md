LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision supersede

`<new>` replaces `<old>`. Both must be decisions; `<new>` must not be SUPERSEDED or REJECTED
itself, and must not already supersede `<old>`. Refuse when `<old>` is already superseded by another
decision (OKF v0.3 `superseded_by` names one replacement): the remedy is to supersede that one
instead, or link with `decision link <new> <old> --rel relaxes`. Refuse when `<old>` is newer than `<new>` (a higher id number: the arguments look swapped); the remedy names the swapped order, and a supersede already made is undone by the general rollback, not a new operation. Re-read both files, then in one change:
on `<old>` set `decision_status: SUPERSEDED`, `status: deprecated` and `superseded_by` to `<new>`'s
file name (its path relative to `<old>`'s directory); on `<new>` add `<old>` to `supersedes`. Log one `supersede` line per file.

**Why:** a link written in one direction only is a half-truth, and the engine writes both under
one lock. `status: deprecated` is OKF's word for "kept for history, no longer current" (§9.3).

Lint (G-D3) reads `superseded_by` as that path: a bare file name (no `/`, `..` or scheme) of a file
beside the record whose own `id` is the id its name leads with, and the mirror and cycle checks run on
that id. A file name with another id inside, or none, is red; the old list of ids is read until
framework 0.7 (§ context-engine record migrate).
