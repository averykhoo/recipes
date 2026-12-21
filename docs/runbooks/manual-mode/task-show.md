LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine task show

Print `id · pri · state · title`, then the aliases, the brief, the open deps (`deps:`) and the
closed ones apart (`closed deps:`), then the body with
`## Log` cut to its 5 newest entries, newest first (`--head 0` for all), or just one `--section`.
An id that is no configured series' (`1h`, `Q9`) is looked up as an alias: find the one record
whose `aliases` lists it, and first print `<alias> is an alias of <id>`. `decision show`, `why`,
`decision find --links-to` and the ids `decision link` and `decision supersede` take resolve an
alias the same way (a criterion id, a path or a `file::symbol` is taken as given). Other writes
take only the record's own id.

**Why:** read-only and bounded. The Log grows without limit, and the newest entries are the ones
that matter. An old id in a commit message or a docstring still finds its record, and the reply
names the record, so nobody mistakes which one answered.
