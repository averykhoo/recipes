LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision set

Set or unset a decision's own frontmatter keys: `decision_status`, `reopen_if` (a REJECTED
decision only: what would justify reopening it), `tags`, `title`, `description`, and any key no
operation owns. Values take the kind's declared types, as in § context-engine task set
(`tags=a, b` is a list; an empty value means null). Refuse, and write nothing, when:
- the key is `type`, `id` or `body_sha` (engine-owned, never changed);
- the key is `status`, `supersedes` or `superseded_by`: use `decision supersede`, which writes
  both directions and the derived OKF status;
- the key is a link field (`relaxes`, `creates`, `amends`, `retires`, `tasks`, `code`, `refs`):
  use `decision link`, or `decision relink` to move a `code` link; no operation removes an id
  link (ids are never reused, so one never goes stale);
- the key is `narrowed_by`: it is the backlink `relaxes` writes, so run `decision link <other>
  <id> --rel relaxes` on the decision that narrows this one;
- the key is `answers` (written once by `ask answer`), or provenance: `actor`, `decided`,
  `session`, `attribution`, `imported_from`, `generated`, `ruled_by` or `aliases` (who decided, who
  ruled on the owner's delegation, when, in which session, from what source and under which earlier
  ids are fixed when the record is created; note a correction with `record amend`);
- the key is `verified` (the owner endorsed it): an endorsement is the owner's words, so record
  them with `record amend <id> "<the owner's words>"`;
- the key is `accepted_by` or `covered_by`: § context-engine decision accept writes them when it accepts a
  decision (who accepted it, and what the acceptance rests on);
- the key is `reopen_if` and the decision would not be REJECTED after the change, or the change
  moves a decision off REJECTED and keeps its `reopen_if` (unset it in the same call);
- the new `decision_status` is `SUPERSEDED`: use `decision supersede <id> <new>`;
- the new `decision_status` is `ACCEPTED`: use `decision accept <id>`, which checks the decision
  is PROVISIONAL and logs the review;
- the new `decision_status` is `BUILT` and the decision is an agent's call (not the owner's own): use
  `decision accept <id> --built`, which checks the review and the task and logs who reviewed it;
- the key is `stale_after` and its value is empty, not a timestamp with its offset, or already
  passed, as in § context-engine task set (G-D4; off with it): unsetting it is taken;
- the decision is already SUPERSEDED and the change touches `decision_status`: a superseded
  decision stays superseded; to bring it back, record a new decision and supersede the one that
  replaced it.

Re-read the file, then change only the named keys in place (a new key goes last). The body and
`body_sha` do not change. Log one `set` line with the changed keys. **Move an owner's decision's status (to BUILT, REJECTED or
DEFERRED) only on the owner's words, recorded first** (`record amend <id>
"<words>"`): the engine cannot tell whether the owner said so, so this rule is the only control.

**Why:** a decision's status, tags and `reopen_if` are not covered by `body_sha`, so they can be
kept current without touching the words; but the keys other operations own carry a rule
(both directions of a link, the derived OKF status, who decided), and a raw edit would skip it.
