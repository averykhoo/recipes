LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision accept

`decision accept <ids>` marks PROVISIONAL decisions reviewed: each becomes `ACCEPTED`. Run it once
the calls named are reviewed, never before: by the owner (the close digest flags each one), or on the
arbiter's verdict under FRAMEWORK §6.5's review list.
`<ids>` are ids, aliases or ranges (`DEC-n..m`, or `DEC-n..DEC-m`: one prefix, low to high, at most 500),
comma- or space-separated, in any number. `--owners` adds every decision still PROVISIONAL that is
the owner's own (`actor` is `owner` or `human:<id>`, in any case, and no `ruled_by`): the born-ACCEPTED
rule of § context-engine record new applied to decisions recorded before it, once, after the
upgrade that added `ACCEPTED`, except one whose `## Amendments` hold hand-written text (an entry
other than `corrected:`, `waived:` or `imported heading note:` each backed by its op line of the same
id, session and actor, an `owner's words (by owner):` entry or a pointer with no text under it, or text not in entry form): an
amendment's actor is whoever recorded it, so the engine cannot tell an agent's call from owner words
there. Such a decision stays PROVISIONAL and the reply lists it (id, how many amendments, by whom);
read its amendments (`decision show <id> --section Amendments`) and accept it by id. `--covered-by <id>` names the owner record the acceptance rests on: a
live story, a charter goal, or an owner's own decision that stands, as § context-engine ask decide reads
its sources. An acceptance the owner gave in chat is first recorded as the owner's words (§ context-engine
record new, or § context-engine ask answer), then accepted `--covered-by` that decision. `--gap` says no
record covers the calls, for calls cheap to undo.

`--built` marks the calls `BUILT` instead of `ACCEPTED`: the one path to BUILT for an agent's call. Give it
ids (never `--owners`), once each call's task is closed and the work verified. It takes a call that is
PROVISIONAL (reviewed and built in one write) or ACCEPTED (reviewed earlier, the usual case:
accept before `task close`, mark BUILT after it). The same checks as a plain accept apply to a caller that is
not the owner: `--covered-by` or `--gap` for a call whose basis was never checked (PROVISIONAL, or ACCEPTED with
no `accepted_by`), none for an ACCEPTED call that has `accepted_by`; the open-question refusal applies to every
call; an existing `covered_by` is never overwritten (a different `--covered-by`/`--gap` is refused). `accepted_by`
is the reviewer: your actor on a PROVISIONAL call, the existing value kept on an ACCEPTED one, and for an ACCEPTED
call with none the actor of the latest `accept` line naming it. The line's own actor is who marked it BUILT.
**Not checked:** that the task's work was verified (your word, as *reviewed* is), and that the task was
not closed as dropped (indistinguishable from one finished): you answer for both. Spell out the ranges, then
refuse, and write nothing, when:
- no id is given and no `--owners`;
- the decision kind's `decision_status` enum in `context.toml` has no `ACCEPTED`: add it, as the
  kit's `context.toml.template` has it;
- an id names no decision (a range must not span a number no decision has), or a record that is
  not a decision;
- `--covered-by` and `--gap` are both given;
- `--covered-by` names no record or charter goal, or one that is not the owner's;
- your actor is not the owner's (`human:<id>`), a decision named is an agent's call (not the owner's
  own), and neither `--covered-by` nor `--gap` is given;
- your actor is not the owner's and an agent's call named has `refs` naming an open question: say
  which; it waits for the owner's answer;
- a decision named is not PROVISIONAL: say which, with its status (a SUPERSEDED one is history,
  with the decision that replaced it; a BUILT one a task carried out; an ACCEPTED one already
  reviewed). With `--built` the allowed statuses are PROVISIONAL and ACCEPTED: any other is named;
- `--built` and `--owners` are both given, or a decision named is the owner's own (it moves to BUILT on
  the owner's words: `record amend`, then `decision set`);
- `--built`, and a decision lists no task in `tasks`, lists one that is no task or is not `state: closed`, or
  lists one whose latest `close` op line is `mechanical` (housekeeping's close checked a commit's trailer, not
  the work): say which;
- `--built`, and a decision has a `covered_by` different from the `--covered-by` or `--gap` given;
- `--built`, and an ACCEPTED decision has no `accepted_by` and no `accept` op line names it (G-W4 is already
  red on it: `decision unaccept <id>`, then run `decision accept <id> --built`);
- `--owners` alone finds no owner's decision still PROVISIONAL, or only ones held back for their
  amendments (the refusal names every one, with the remedy above).

Check every decision first, and skip (list, never count only) each owner's decision the sweep adds
whose amendments are as described; then, on each, replace `decision_status: PROVISIONAL` with
`decision_status: ACCEPTED` in place (`BUILT` under `--built`, also from ACCEPTED), set `accepted_by: <your actor>` (replacing one already there,
else as a new key, last; under `--built` the reviewer as above, and an existing one is kept), and, when given, `covered_by: <the record's id>` or `covered_by: gap` (an existing one is kept). The
body and `body_sha` do not change. Log ONE `accept` line for all of them, not one per decision: `id`
the ids folded into ranges, `path` the first file, `ids` and `paths` every id and file in order,
`fields` `["decision_status", "accepted_by"]` (under `--built` always both), then `"covered_by"` when it was written. It is not a
milestone: the line rides along to the next commit, which carries every file in `paths`.

**Why:** PROVISIONAL means one thing, an agent's call awaiting review: an owner's own word is born
ACCEPTED, so the review queue holds only calls someone must still look at. One op for a whole review,
in one line, keeps a review of sixty calls from being sixty `decision set` lines. `decision set`
refuses `ACCEPTED`, `accepted_by` and `covered_by` so that every acceptance is in the op log; lint
(G-W4) fails an agent's call that is ACCEPTED with no `accept` line naming it, and one without
`accepted_by` unless the line that accepted it predates the key (its `fields` lack `accepted_by`).
`accepted_by` keeps an agent's acceptance from reading as the owner's agreement; `covered_by` says
what it rests on; a call whose question is still open waits for the owner's answer. Whether the calls
were really reviewed is the caller's word: the line and `accepted_by` record who said so.
`--built` keeps BUILT from being set by hand on an agent's call: `decision set` and `record new` refuse it, and
lint (G-W4) fails a BUILT agent's call with no `accepted_by` (decided on or after the engine's cutover date,
and not imported), so a BUILT call always names who reviewed it before its task carried it out.
