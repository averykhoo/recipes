LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine baton expire

Over MCP this is the tool `mcp__context-engine__hk_expire_batons`, not `baton_expire`.

Housekeeping: actor `process:housekeep` unless the caller gives one. For every open baton or
pause from a session with 2 or more closes/pauses after it:
1. new task at LATER, titled `Expired <id>: <title>` (cut at a word to fit 120 characters, ending `...`), `source: <id>`,
   body: the task body template with its first line replaced by
   `Expired <id> from session <s>: <title>. Converted by housekeeping (G-W3); read <path>.`
   No cap check: LATER has none.
2. on the baton or pause, set `state: expired` and `expired_to: <new task id>`.

Both writes are `mechanical: true` in the op log.

**Why:** work carried over from earlier sessions must not drift for ever, and turning it into a task keeps it without
blocking orientation (G-W3).
