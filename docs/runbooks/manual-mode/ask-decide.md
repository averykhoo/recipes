LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine ask decide

Closes an open owner question with the agent's own decision, when the question follows from what
the owner already said (FRAMEWORK §5.3). You need the reasoning (`why`), a title, the ids it is
derived from (`sources`), one second opinion from the arbiter (FRAMEWORK §6.6) verbatim
(`opinion`), and who gave it (`opinion_by`, a model id). Any session with an open stub may do it.

1. The question must be an owner question (`ASK-n`). Your actor must be an agent's
   (`<harness>/<model-id>`, not `human:` or `process:`): the decision's actor is `agent
   (<model-id>)`, the text after the first `/`, and never `owner` or `owner asked`.
2. Stop if the title or the why is empty, if the opinion or `opinion_by` is empty, or if
   `opinion_by` is `owner` or `human:<id>` (the owner's words are never a second opinion).
3. Stop if a line of the why or of the opinion starts `## ` (it would split the decision's
   sections; this also keeps a `## Amendments` line, whose text would fall outside `body_sha`, out).
4. Stop if there are no sources, if one names no record (resolve an alias as elsewhere) and no
   charter goal, if the question itself is listed, or if none is owner-authored: a story with
   `story_status: live`, a decision whose `actor` is `owner` or `human:<id>` (any case, no
   `ruled_by`) that is not SUPERSEDED or REJECTED, or a charter goal id.
5. Stop if the question is not `state: open` (already closed), carries `answered:` (open and
   answered is a by-hand reopen, G-W4: restore it from git), or carries `agent_decided:` (the same).
6. Stop if `[working] ledger` is unset or your session has no `kind: open` stub, if the body of
   step 7 cites an id no record has (as § context-engine record new step 2), or if closing the
   question would leave an ACTIVE-PLAN doc that names it as its last open item unfrozen (as
   § context-engine ask answer does).
   Nothing is written until every stop has passed.
7. New decision `DEC-n`: `title`, `actor: agent (<model-id>)`, `decided: <today>`, `session:
   <key>`, `decision_status: PROVISIONAL`, `refs: [ASK-n, <each source>]` (no id twice), and **no**
   `answers`. Body, with CRLF read as LF and the why, the opinion trimmed of outer whitespace
   (the opinion otherwise as given):

   ```
   Agent decision closing ASK-n, PROVISIONAL until the owner confirms it (`decision accept` on this decision) or overturns it (`ask answer ASK-n`).

   <why>

   Derived from: <the sources, comma-space joined>.

   ## Second opinion

   <opinion_by>, <today>, verbatim:

   <opinion>
   ```

   Stamp its `body_sha` at once.
8. On the question set `state: closed`, `status: deprecated`, `closed: <key>`, `last_asked:
   <key>`, `agent_decided: {on: <today>, session: <key>, decision: DEC-n}` and `updated`. Append
   `- <key> (<actor>): decided by the agent, PROVISIONAL until the owner confirms or overturns it: DEC-n`.
9. In your stub, delete any `- **decided:**` line and add one at the end, as § ask raised does for
   `asked:`: `- **decided:** <every question id decided so far this session>`, comma-space
   joined. Op log: `ask.decide`, id your key, the ledger's path, fields `["decided"]`.
10. Steps 4 and 5 of § ask answer: report what it unblocks (a decided question counts as closed
    exactly as an answered one), and check NOW. At your close, name each question with its
    decision in the summary (`ASK-n decided by the agent as DEC-n (overturn: ask answer ASK-n)`,
    § session close step 3).

Not checked: whether the question really follows from its sources, and whether the opinion agrees
with the decision. Both are judgement, and the opinion sits verbatim in the body for the owner's
review. The owner confirms the decision with § context-engine decision accept, or overturns it
with § context-engine ask answer; § context-engine task reopen refuses a decided question. Lint
(G-W4) fails a question carrying `agent_decided:` that is open, that names no decision, whose
decision is the owner's, or whose `refs` do not name the question.

**Why:** a question the owner's own records already settle should not cost the owner's attention,
but a decision an agent made must never pass for the owner's words (FRAMEWORK §6.5). So it is a
PROVISIONAL decision under the agent's own actor, grounded in an owner-authored record, checked by
a second opinion kept verbatim where the owner can read it, and named in the digest, so the owner
can overturn it. Closing the question points to that decision, as an answer does, so nothing it
blocks waits.
