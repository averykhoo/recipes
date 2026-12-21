LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision unaccept

`decision unaccept <ids>` takes an agent's acceptance back: each `ACCEPTED` decision goes back to
`PROVISIONAL` and loses `accepted_by` and `covered_by`, which named a reviewer and a basis for a review
that no longer holds. `<ids>` are ids, aliases or ranges, as for § context-engine decision accept. It
also takes a `PROVISIONAL` decision that still carries `accepted_by` or `covered_by` (what an old `decision
set ... PROVISIONAL` left behind, and lint G-W4 fails): that is the repair. Refuse, and write nothing, when:
- no id is given, or an id names no decision (a range must not span a number no decision has);
- a decision named is the owner's own (`actor` is `owner` or `human:<id>`, no `ruled_by`): it was never an
  agent's call awaiting review, and nothing takes the owner's word back; record new words instead;
- a decision named is `BUILT` (a task carried it out) or `SUPERSEDED` (history), or any status but `ACCEPTED`
  and `PROVISIONAL`: say which, with its status;
- a decision named is `PROVISIONAL` with neither `accepted_by` nor `covered_by`: nothing to undo.

Check every decision first; then, on each, set `decision_status: PROVISIONAL` and delete the `accepted_by` and
`covered_by` lines (when present). The body and `body_sha` do not change. Log ONE `unaccept` line for all of
them, like `accept`: `id` the ids folded into ranges, `path` the first file, `ids` and `paths` every id and
file in order, `fields` `["decision_status", "accepted_by", "covered_by"]`. It is not a milestone: the line
rides along to the next commit, which carries every file in `paths`. The latest `accept` or `unaccept` line
naming a decision is the one that stands: G-W4 reads that order, so a decision hand-edited back to `ACCEPTED`
after an `unaccept` is red, whatever older `accept` line names it.

**Why:** `decision set` refuses `accepted_by` and `covered_by`, so before this op a decision returned to
`PROVISIONAL` kept a reviewer's name for a review that no longer held. One op clears the
state and the record in one logged write; lint (G-W4) fails a `PROVISIONAL` decision carrying either key.
