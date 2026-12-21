LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision show

A read. Print `<id> · <decision_status> · <title>`, then `actor`, `decided`, `session` and
every non-empty link field and `tags`, one per line, then, for an owner's decision whose
`## Amendments` hold entries the engine did not write (a hand amendment by an agent), the line
`amendments: N by <actors> (not covered by an owner's acceptance)`, then the body, or only the
`## <section>` asked for (e.g. `Amendments`).

**Why:** one decision's status and links come first, so a reader rarely needs the whole file.
