LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine task import

Bring a legacy board in with its history (FRAMEWORK §11.4): `task import <file> [--kind <board
kind>]`. Nothing is written if any check fails.
1. The file is JSON Lines, UTF-8 (a byte-order mark is read past): each non-blank line is one
   object, `{"id": "<id>", "fields": {...}, "body": "<text>"}`, `body` optional, no other key.
   Name every line that is not one at once, and stop.
2. The kind is a board kind. Each id is new, as § context-engine task new step 3 says for a kept
   number, and no two lines share one. Write each value as given, with nothing defaulted (no
   `moved`, `updated`, `source` or body the line lacks); a string under a key the kind types
   `date` or `int` becomes one. A value under a key the kind types `key` must be a session key
   (a date and letters): a plain date (`moved: 2026-07-29`) stops the import, naming its line and
   id; keep such a value in a key of the repo's own (`legacy_moved`), never converted.
3. Write each file as § context-engine task new steps 4 and 5 say (its path from its title), with
   `type`, `id`, then the fields as given, and `status: deprecated` on one whose `state` is
   `closed` (a `status` the `state` contradicts stops the import). Each record must pass the
   kind's schema.
4. One op line per record (§ What every write does): `"op": "import"`, `"fields"`: every
   frontmatter key, and `"as"`: each of `moved`, `updated`, `closed` and `last_asked` the record
   holds, with its value (no `as` when it holds none). No tier cap, deps or goals check: run lint
   on the result. Not a milestone: commit it by path.

**Why:** G-W7 checks every `moved`, `updated`, `closed` and `last_asked` against the op log, so a
legacy value no operation wrote is red; the import line's `as` records the values it kept, and
G-W7 checks the file against them, so a later hand edit is still red. A plain date is refused
because a session-key field holds only a key, and converting one would invent history.
