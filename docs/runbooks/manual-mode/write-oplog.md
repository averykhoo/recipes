LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### The op log line

`at` is local time with its offset. `fields` lists the keys changed, plus `"body"` if the body
changed. `mechanical` is `true` only for housekeeping and the `--mechanical` flag. `as`, only on
`hk.stamp_asked` and `task import` lines, maps a session-keyed field to the key it was set to when
that is not the writer's session: `"as": {"last_asked": "<the receipt's key>"}` (G-W7 checks the
field against it); a `task import` line maps each of `moved`, `updated`, `closed` and `last_asked`
the record holds to its kept legacy value.
`lane`, only on a line written with `CE_AGENT` (`--agent`, MCP `agent`) set, comes right after
`session`: the task id the subagent works on; a line without it is the coordinator's.
`ids` and `paths`, only on a line that stands for several records (`decision accept`), list each
record's id and file, in the same order; `id` is then the list folded into ranges (`DEC-n..m, DEC-k`)
and `path` the first file. Every file in `paths` goes into the commit that carries the line, as
`path` does.
`guard` and `text`, only on a `waive` line, name the guard and the exact text it signs off.

| Operation | `op` | `id`, `path` | `fields` |
|---|---|---|---|
| any new record (task, question, decision, baton, pause) | `new` | the record | every frontmatter key, `type`, `id` and `body_sha` included |
| task set, promote, dep, comment, touch, close, reopen, section | `set`, `promote`, `dep`, `comment`, `touch`, `close`, `reopen`, `section` | the item | the changed keys, then `updated`, then `body` if the body changed |
| ask raised | `ask.raised` | one line per question, then one with id = session key, path = the ledger | `["last_asked", "updated"]`; the ledger line `["asked"]` |
| ask later, ask answer | `ask.later`, `ask.answer` (answer also writes a `new` line for its `DEC-n`; `ask new --answered` writes the question's `new` line first; with `--grant`, no `DEC-n`, and a second `ask.answer` line with id = session key, path = the ledger) | the question | the changed keys, `updated`, `body`; the `--grant` ledger line `["granted"]` |
| ask decide | a `new` line for its `DEC-n`, then `ask.decide` | the question; then a second `ask.decide` line with id = session key, path = the ledger | the changed keys, `updated`, `body` (`state`, `status`, `closed`, `last_asked`, `agent_decided`); the ledger line `["decided"]` |
| baton done, pause resume | `baton.done`, `pause.resume` | the record | the changed keys |
| baton expire | `new` then `hk.expire_batons`, both mechanical | the task, then the baton or pause | as above |
| hk close | `close`, mechanical (the task close's line) | the item | as task close |
| hk stamp | `hk.stamp_asked`, mechanical, one line per question, with `as` | the question | `["last_asked", "updated"]` |
| session start, close, pause, abandon | `session.start`, `session.close`, `session.pause`, `session.abandon` | id = session key (for abandon, the abandoned stub's), path = the ledger | `["kind"]` |
| session tasks | `session.tasks` | id = session key, path = the ledger | `["tasks"]` |
| banner set | `banner.set` | id = session key, path = `HANDOFF.md` | `["banner"]` |
| record stamp, record amend | `stamp` (one line per id), `amend` | the record | `["body_sha"]`; `[]` (`amend --speaker` adds `speaker`, `--see` adds `see`) |
| record correct | `correct` | the record | `["body"]` (the stamp is untouched) |
| record waive | `waive` | the record | `["body"]` (the stamp is untouched), plus `guard` and `text` |
| record retire | `retire`: one line for the successor, then one for the story | the record | the successor: `["supersedes"]`; the story: `["story_status", "status", "superseded_by", "body"]` (no `superseded_by` without a successor) |
| record migrate | `migrate`: one line per record rewritten | the record | `["superseded_by"]` (no body change, `body_sha` untouched) |
| record confirm | `confirm` | the story | `["story_status", "body"]` |
| decision supersede, decision link | `supersede`, `link`: one line per record changed | the record | the changed keys |
| decision relink | `relink` | the decision | `["code"]` |
| decision set | `set` | the decision | the changed keys (no `updated`: decisions do not carry it) |
| decision accept | `accept`: ONE line for every decision accepted | id = the ids folded into ranges, path = the first file, `ids` and `paths` = every one | `["decision_status", "accepted_by"]`, then `"covered_by"` when it was written |
| decision unaccept | `unaccept`: ONE line for every decision unaccepted | id = the ids folded into ranges, path = the first file, `ids` and `paths` = every one | `["decision_status", "accepted_by", "covered_by"]` |
| decision import | `import`, one line per record | the record | every frontmatter key |
| task import | `import`, one line per record, with `as` when it holds a session-keyed value | the record | every frontmatter key |
| task close of an item with residuals | `register.append`, before the `close` line | the task, path = the register | the new register ids |
| register retire | `register.retire`; with `--into`, a second line for the target | id = the entry (then the target), path = the register | `["retired"]`; the target's `["merged"]` |
| id reserve | `id.reserve`, one line per id | id = the reserved id, path = `""` (it writes no file) | `[]` |
| doc freeze | `doc.freeze` | id and path = the doc | `["liveness"]` |
| doc archive | `doc.archive`, three lines | id = the old path; path = the old path, then the archived copy, then the redirect table (`--lines`: the doc, then the archive file, then the table) | `["moved"]` (`--lines`: `["pruned"]`), `["archived"]`, `["redirect"]` |
| criterion new, criterion set | `criterion.new`, `criterion.set` | id = the criterion, path = the criteria file | `["row"]`; the header names of the columns changed |
