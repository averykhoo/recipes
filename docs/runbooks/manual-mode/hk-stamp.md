LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-hk.md](about-hk.md) first.

### context-engine hk stamp

`context-engine hk stamp` (MCP `hk_stamp_asked`). By hand: for every finished ledger entry
(not `kind: open`), read the ids its `asked` receipt (or `- **asked:**` line) opens with (§ context-engine session close, step 3). For each
open question among them, take the newest such entry's key; if the question's `last_asked` is
empty or older than that key, set `last_asked: <that key>` and `updated: <your key>`, and log
`hk.stamp_asked`, mechanical, with `"as": {"last_asked": "<that key>"}`.

**Why:** a question raised in chat restarts its overdue clock (FRAMEWORK §5.3), but an `asked`
receipt written by hand, or given to `session close --asked` without `ask raised`, stamps
nothing, so the question would come back as overdue though the owner saw it. Only the ids a
receipt opens with count, so `none raised: ASK-30 ...` restarts no clock; an id it opens with counts
whatever follows it (`ASK-1 not raised` names ASK-1), so write a question that was not raised after
a word.
