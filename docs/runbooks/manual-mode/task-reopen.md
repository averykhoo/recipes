LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine task reopen

A message is required, and the item must be closed. **Never reopen an owner question that
carries `answered:`**, and never delete its `answered:`: its answer is a decision (the one
`answered: {decision: DEC-n}` names). To change the answer, `record amend DEC-n` or
`decision supersede DEC-n <new>`, where DEC-n is the decision that stands now (follow its
`superseded_by`); for a follow-up, `ask new` citing ASK-n and DEC-n. A question
closed without `answered:` (by a `task close` run before `close` began refusing questions) may be
reopened: that is its repair. **Never reopen an owner question that carries `agent_decided:`**
either (and no `answered:`): an agent closed it with a PROVISIONAL decision, and a reopened
question beside that live decision is a limbo. Overturn it with § context-engine ask answer, or
confirm the decision with § context-engine decision accept. Set `state: open`, set `closed:` to null, delete `status`, and set `moved` and `updated`.
Append `- <key> (<actor>): reopened: <message>`.

**Why:** the mirror of close, keeping G-W4 true. Reopening an answered question would leave it
open while claiming an answer; clearing `answered:` instead would orphan the decision whose
`answers:` names it, and a second `ask answer` would make two decisions answer one question
(FRAMEWORK §5.3). A question an agent decided has no owner answer to protect, but the decision
that closed it is live, so only the owner's answer or acceptance moves it on.
