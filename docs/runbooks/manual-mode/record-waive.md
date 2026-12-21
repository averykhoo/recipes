LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine record waive

Sign off one exact text that lint G-D3 fails in a stamped decision or story (any append-only
record), with the reason. It writes no byte above its entry.
1. Only when G-D3 fails text inside a stamped record (above `## Amendments`, or in an earlier
   amendment) that cannot be fixed by an edit: an append-only body is never edited, and an
   amendment only adds below it, so a citation of a section its target really lacks is waived,
   not amended. A waiver signs a red off; it does not fix it.
2. The record must be stamped and its hash must match (as `context-engine record amend`). Copy
   the exact text from the record, one line, **not** from lint's line: lint prints `<id> § <n>`
   with one space, whatever the record has.
3. Stop if the text is not in the body, if the guard is not G-D3, if G-D3 is off, or if removing
   the text from those lines would not clear a G-D3 line (compare lint's G-D3 lines for the
   record, before and with the waiver), or if the entry's own line (it repeats the text, and
   carries the reason) would add a red: the reason cites no id that is no record.
4. Count the text's non-overlapping occurrences in the body (below the frontmatter; the new
   entry goes at the end, so the whole body is above it).
5. Append an amendment as in § context-engine record amend, with the text
   `waived: G-D3 x<count> (+<length of the text in characters>) "<text>" because: <reason>`, one
   line.
6. Append the op line (§ What every write does) with `"guard": "G-D3", "text": "<text>"`.
7. Name it in the close digest (procedures § Clean close, step 2). To withdraw it, delete the
   entry line (or revert the commit before a push): the text is red again.

Lint then skips the text for G-D3 in that record only, on every line up to the entry's own and on
none below it: the same text in a later amendment, or in another record, is red. An entry with no
`waive` op line behind it, or one edited by hand, fails G-D10 and waives nothing. An amendment
opening with the word `waived:` is read as an entry, just as one opening `corrected: at` is read
as a correction. Not checked: that a waiver still hides anything (a text's target id may exist now),
and an edit to the reason.

**Why:** lint checks at rest bodies that may not be edited. Superseding to silence lint, or
turning G-D3 off, misstates the record. A waiver keeps every citation either resolvable or visibly
signed off, one text in one record, and never covers text written after it.
