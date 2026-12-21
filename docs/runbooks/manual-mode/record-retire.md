LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine record retire

Retire a story (the kind `[guards] stories` names): the owner withdrew it, or it was recorded
again to replace a broken record (the wrong goal, actor or status when it was created: lint G-I1 and G-I2
name this step). `record retire <id> --by <who> --why "<words>" [--superseded-by <new id>]`.
1. Say whose call it is. `--by owner` (or `human:<id>`): the owner withdrew it, and `--why` is
   their words, verbatim (or written to a file and passed with `--file`). `--by agent`: allowed
   only with `--superseded-by`, which names the replacement story (a new record with the same
   words, made by § context-engine record new, with the story's body as it is and the right fields; redo a `corrected:` insertion with § context-engine
   record correct); `--why` says what was wrong. An agent never withdraws owner intent on its
   own: stop, and ask the owner.
2. Check before any change. The story's hash must match (as § context-engine record amend). A
   successor must be a story, not the same one, and not retired; for `--by agent`, its words as
   typed must be the story's: the body hash of both (§ The two hashes, corrections undone) is
   the same. A story that an earlier `retire` line of the op log retired is final, even if a hand
   edit has since undone it: stop; restore it from git, and to bring its intent back, record a
   new story. A story already `retired` with no such line was retired by hand: retire it here,
   so who and why are recorded. Stop as § context-engine record amend does if step 3's amendment
   cites an id no record has.
3. On the successor: add the story to `supersedes` (a list; a new key goes last). On the story:
   set `story_status: retired`, set `status: deprecated`, and with a successor add it to
   `superseded_by` (a path: the successor's file name, in the same directory; OKF v0.3 §6), each new key going last in that order. Then append an amendment
   as in § context-engine record amend, with the text `retired (by <who>): <why>`, or
   `retired (by <who>; superseded by <new id>): <why>`.
4. Log one `retire` line for the successor, then one for the story (table above), and commit
   them together. The successor goes first because its change is safe to repeat: if the story's
   write fails, the step can be run again.
5. With a successor, the criteria that came from the story still name it in their `from` cells,
   and lint G-T1 says a `live` successor has none: add the successor's id to those cells. A
   successor that is an agent's reconstruction is created `unconfirmed` (§ context-engine record
   new), so a confirmation of the story does not carry over: it waits for § context-engine record
   confirm, and G-T1 does not read it until then.

**Why:** a story is the owner's words, so retiring one is owner intent, as recording it is: who
decided and why are kept with the story, under its amendments, and the op log line is what lint
reads. G-I2 fails a story marked retired that no logged `retire` retired (a hand edit of
`story_status`), and a story that a logged `retire` retired but that is no longer `retired` with
`status: deprecated`: a retirement is never undone, so the history stays readable. An agent's
retirement needs the story's own
words on the successor, so it moves a record and never drops owner intent. `status: deprecated`
is OKF's word for "kept for history, no longer current" (FRAMEWORK §9.3); a retired story
serves no goal (G-I1) and needs no criterion (G-T1).
