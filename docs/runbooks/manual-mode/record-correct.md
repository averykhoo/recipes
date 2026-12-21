LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine record correct

A bracketed insertion into a stamped decision or story (any append-only record): a typo, a
missing word, a `[sic]`. It only inserts.
1. The record must be stamped and its hash must match (as `context-engine record amend`).
2. Take the original text: the body above `## Amendments`, in the body hash's canonical form
   (LF, outer newlines stripped, one final `\n`; § The two hashes). Find `after` in it: it must
   occur exactly once (count overlapping matches); if it is missing or occurs twice, stop and
   pick a longer anchor. The anchor and the text are each one line, and stop as § context-engine
   record new step 2 does if the body as it would read, `[text]` in place and step 4's
   `corrected:` entry (which repeats the anchor) included, cites an id no record has that it
   did not cite before.
3. Insert `[text]` right after it. Note the offset: the number of characters (not bytes) of the
   canonical text before the `[`.
4. Append an amendment as in § context-engine record amend, with the text
   `corrected: at <offset> (+<length of [text]>) inserted "[text]" after "<after>"`.
5. Leave `body_sha` alone: it pins the words as typed, and a stamp is never replaced.

Undoing the corrections newest first (remove `<length>` characters at `<offset>`) gives back
the original text exactly; lint G-D10 does that, fails a record whose `corrected:` lines do not
match, and hashes the result against `body_sha`, so a bracket whose `corrected:` line was
deleted fails too.

**Why:** a strict body hash would forbid fixing a typo, and a free edit would let anything
change. An insertion that can always be undone keeps the words as typed readable under the fix
(FRAMEWORK §6.5); a change of meaning is an amendment, never a correction.
