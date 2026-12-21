LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine id reserve

For a batch of records that cite each other (linked tasks, a decision and the tasks it names), or
a draft that cites a record not yet written: hold their ids first, cite those, then write each
record with `--id`. Only a board kind or an append-only kind (the ones `task new`, `ask new` and
`record new` create).

1. How many: one id or more, up to twenty at a time.
2. The first id: one above the highest number of the series in a file name, an `id:` key, a `new`
   or `import` line of the op log, or an `id.reserve` line. The rest follow it.
3. Append one `id.reserve` line per id to the op log (§ What every write does): `path` is `""`,
   `fields` is `[]`. It is not a milestone: the next commit carries the lines.
4. Write each record as its operation says, with the reserved id (`task new --id`, `ask new --id`,
   `record new --id`), in this session. An id another session reserved is never taken: the
   `id.reserve` line's `session` says whose it is. An id reserved and never written stays a gap.
5. Before committing, every reserved id the batch cites must be written: lint G-D3 fails a body
   that names an id no record has.

**Why:** a batch whose bodies name each other's ids, written before the ids existed, cited the
wrong records, and the bodies are append-only (adhoc AAR entry 31); an agent that cannot learn an
id wrote a `DEC-<NEW>` placeholder instead (entry 32, lint G-D2). Held in the op log, a reserved id
is one no other write hands out, so the citation is right before the record exists.
