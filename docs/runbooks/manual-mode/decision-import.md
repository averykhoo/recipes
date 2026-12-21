LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision import

Turn a single-file decision log (FRAMEWORK §11.4) into one record per entry. Do it on a copy and
on a branch; nothing is written if any check fails.
1. Each entry's id becomes the kind's `prefix` and the entry's number (`D-27` becomes `<prefix>-27`);
   an entry whose id changed keeps its old id in `aliases: [D-27]`, under G-D2's alias rule (§
   lint). No two entries may end with one id, an entry in the kind's own prefix is written as the
   engine writes it (`<prefix>-1`, not `<prefix>-01`), no new id's number may already be in the series, no
   old id may already be a record's alias, and no rejected row may already be a REJECTED record
   with an `imported_from` and the same title (each was imported before): import only the
   entries added since, without the rejected table, and record one whose number is taken as
   `context-engine record new` does, with `aliases: [<old id>]` and the next free number.
2. Each entry starts at a heading `### <id> -- <title> *(<attribution>)*` at the start of its
   line, optionally followed by ` -- <note>` (`—` and `–` work as the dash), and runs to the next
   entry heading; the last entry runs to the end of the log. A `#` or `## ` heading inside it
   stays in its text, except headings with nothing under them just before the next entry or the
   end (a log's date groups, `## 2026-08-29`). A heading inside a code fence or an HTML comment
   block (`<!--` to `-->`) is text. Its text is copied verbatim; an entry with no text stops the
   import. Text no record holds (before the first entry, bar the rejected table of step 5, and
   those empty headings) is not imported, and the output names it by line; the dry run's id map
   also lists every `#`/`## ` heading kept inside an entry, by line, so check that each belongs
   where it landed (a group heading with an intro under it, such as `## Earlier` followed by a
   paragraph, lands in the entry above, and an appendix after the last entry lands in that
   entry: move it above the first entry in the copy), and, in a list of its own, every `###` to
   `######` heading kept inside one (sub-headings, kept as text). A log with no entry heading
   stops the import, naming its `###` headings. Line numbers in the output are those of the file
   given: after normalising a copy, they are the copy's.
   The import stops, naming every such line at once, on a line it cannot read:
   - a `### ` heading that starts with an id but is not an entry heading (`### D-107 FIX`,
     `### D-4 (amended)`, a letter id such as `### D-159b -- ...`, and an entry heading not at
     the line's start or with its id dressed, ` ### D-2 -- ...`, `###  D-2 -- ...`,
     `### **D-2** -- ...`, `### [D-2] -- ...`). It is never folded into the entry above: move
     it, in the copy, under a `## Amendments` heading at the end of its parent's text
     (`D-107`'s, `D-159`'s), where an id-like heading naming that same entry is part of the
     entry; or write it as an entry heading of its own; or make it `####`. An amendment written
     as a full entry heading of its parent's id under that `## Amendments` stops the import too:
     write it `### D-107 FIX`, with no dash or attribution;
   - an attribution with no actor, a date where the actor goes (`*(2026-07-25)*`), a date inside
     the actor with no comma before it (`*(made normative 2026-07-24)*`), or no date; write
     `*(unrecorded, <date>)*` when the log does not say who decided, never a guessed actor (the
     date from git history if the log has none);
   - a `#` or `## ` heading after an entry's own `## Amendments` (its text would be an
     amendment, not stamped), and a `## Amendments` line inside a code fence or comment in an
     entry (the record's stamp would end there);
   - a code fence or an HTML comment that is never closed.
   An entry whose text has its own `## Amendments` heading keeps it, the last entry too: the text
   above it is stamped (`body_sha`), the text under it becomes the record's first amendments,
   verbatim, and a heading note (step 4) is appended after them.
3. Frontmatter: `title`; `actor`, the attribution up to its first comma or semicolon (`unrecorded`
   when the log names no one, kept as written); `decided`,
   the last `YYYY-MM-DD` in it; `session`, the importing session; `decision_status: BUILT`
   unless the note says `SUPERSEDED by <id>`; `attribution`, the whole parenthetical, when it
   says more than `<actor>, <date>`; `imported_from`, the log's path.
4. The note: `SUPERSEDED by <id>`, `supersedes <id>`, `relaxes <id>`, `relaxed by <id>` and
   `narrowed by <id>` become links to the new ids, written on both records (a link to an id not
   in the log stops the import); a SUPERSEDED record also gets `status: deprecated`. The note
   itself is kept, old ids and all, as an amendment: `imported heading note: <note>`. `superseded_by`
   is written as the new record's file name (`<id>-<slug>.md`, the slug of its title), and an entry
   that two notes give two replacements stops the import (reword one note as `narrowed by <id>`).
5. The first `## ` section before the first entry whose heading says "rejected" and holds a
   table outside a fence or comment (one inside an entry is that entry's text; a second table in
   that section stops the import): each row becomes a
   `decision_status: REJECTED` record with the next free id above the highest imported one, in
   row order, and no alias. Title: the first
   cell; body: the line *Imported from the table under*, the heading as `` `## <heading>` `` and
   a colon, then a blank line, the header line, the separator line and the row, verbatim;
   `actor: agent`; `decided`: the last date in the row's middle cells, else the date of the
   first entry its last cell names; `refs`: the new ids of the entries its last cell names;
   `attribution`: which table, and where the reasoning is.
6. Stamp every record and log one `import` line each, with `"note": true` (after `mechanical`) on the line of a
   record given a heading note (step 4) and `"note": false` on every other: only a `true` line backs an
   `imported heading note:` entry (§ context-engine record amend).
7. The id map, one table row per record (`| id in the log | record | status | title |`, a
   rejected row's first cell `(rejected table row <n>)`), under a title and a FROZEN line, saved
   as an evidence doc, with a `## Not imported`, a `## Headings kept inside entries` and a
   `## Sub-headings kept inside entries` list (step 2); `--dry-run` prints it, ready to save, after its summary, and writes nothing to the
   repo, not even the lock file. Every entry the import set BUILT because the log gave no status is
   reviewed, and `decision set <id> --set decision_status=<status>` corrects any that was parked,
   deferred or not built.

**Why:** the import gives a homogeneous series and keeps each number, and each old id stays a
resolvable alias, so a commit message or a docstring that cites `D-27` still finds its record;
verbatim text and a stamp make the move checkable line by line; all or nothing means a
half-import never lands. A rejected row becomes a record so "what was rejected that touches X" is
a query.
