LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine ask answer

1. The question must be open and carry no `answered:`, and you need the owner's words verbatim
   (the engine takes them as an argument, or written to a file and passed with `--file`). Open with `answered:` means someone reopened it by hand (G-W4): restore `state: closed` and
   `status: deprecated` from git and change the answer through its decision, as in `task reopen`.
2. New decision `DEC-n`: `title`, `actor: owner`, `decided: <today>`, `session: <key>`,
   `decision_status: ACCEPTED` (`PROVISIONAL` if the decision kind's enum lacks `ACCEPTED`), `answers: ASK-n`. Body:
   `Owner, answering ASK-n: *"<words>"*`. Stamp its `body_sha` at once.
   **If the owner delegated the ruling** ("you decide", and an agent or another human made the
   call; the engine takes the ruling with `--ruling` or `--ruling-file` and who made it with
   `--ruled-by`, both or neither): the words are only the owner's delegating words, `actor: owner
   asked`, `decision_status: PROVISIONAL` (the ruler's call, reviewed later through § context-engine
   decision accept), add `ruled_by: <who ruled>` (never `owner`), and the body is
   `Owner, answering ASK-n by delegating the ruling to <who ruled>: *"<words>"*`, a blank line,
   `## Ruling`, a blank line, `Ruled by <who ruled> on the owner's delegation; only the quote above
   is the owner's words.`, a blank line, then the ruling. Stop if the words hold a `## Ruling`
   heading of their own (G-I3, unless `[guards] off` names it), or if the words or the ruling
   hold a `## Amendments` line (the text below it would fall outside `body_sha` and read as a
   later amendment; this stop holds whatever `[guards] off` names), and stop as § context-engine
   record new step 2 does if the body cites an id no record has.
3. On the question, set `state: closed`, `status: deprecated`, `closed: <key>`,
   `last_asked: <key>`, `answered: {on: <today>, session: <key>, decision: DEC-n}` (with
   `ruled_by: <who ruled>` added for a delegated ruling) and `updated`.
   Append `- <key> (<actor>): answered by the owner: DEC-n` (for a delegated ruling,
   `- <key> (<actor>): answered on the owner's delegation, ruled by <who ruled>: DEC-n`).
4. Report what it unblocks: open items whose deps include it and whose deps are now all closed,
   plus everything in its `blocks`.
5. If the question was at NOW, check NOW as in § task close and tell the owner.

Without `--grant`, stop before step 2 if the title is empty: the decision needs one.

**A one-off permission** (`--grant`, no `--title`): the owner said yes to one thing (a push, a
release) and made no choice that later work must keep, so no decision is written. Step 1 as
above, then, in place of steps 2 and 3:

1. Stop, before writing anything, if a title, a ruling or `ruled_by` is given (a ruling is a call:
   drop `--grant`), if the words are empty, if a line of them starts `## ` (it would end the
   section), or if `[working] ledger` is unset or your session has no `kind: open` stub.
2. On the question, add a `## Grant` section above `## Log` holding exactly
   `Owner, granting ASK-n: *"<words>"*` (the words with CRLF read as LF and outer whitespace
   stripped). Its hash is `sha256:` and the hex sha256 of that text plus one `\n`, in UTF-8. Set
   `state: closed`, `status: deprecated`, `closed: <key>`, `last_asked: <key>`,
   `answered: {on: <today>, session: <key>, grant: <the hash>}` (no `decision` key) and `updated`.
   Append `- <key> (<actor>): granted by the owner, a one-off permission: no decision`.
   Op log: `ask.answer`.
3. In your stub, delete any `- **granted:**` line and add one at the end, as § ask raised does for
   `asked:`: `- **granted:** <every id granted so far this session>`. Op log: `ask.answer`, id
   your key, the ledger's path, fields `["granted"]`.
4. Steps 4 and 5 above. At your close, quote each grant's words in the summary
   (`ASK-n granted: "<words>"`, § session close step 3).

Never edit the `## Grant` words afterwards, nor write the section with `task section`: lint
(G-W4) fails a question whose section is missing or whose text no longer hashes to its `grant`.

**Overturning an agent decision.** A question closed by § context-engine ask decide (closed, with
`agent_decided: {decision: DEC-a}` and no `answered:`) takes the owner's answer, which overturns
the agent's call. The inputs are the owner's words and a title, as above; stop before writing
anything if `--grant` is given (a grant mints no decision, so it cannot overturn one), if the
title is empty, or if `DEC-a` is not a decision. Then, in place of step 1's open check: write the
owner's decision `DEC-n` as steps 2 does (`answers: ASK-n`, or the delegated form); on the
question set `answered: {on: <today>, session: <key>, decision: DEC-n}` (with `ruled_by` added
for a delegated ruling) and `last_asked: <key>`, leave `state`, `status` and `closed` as they are,
set `updated`, and append `- <key> (<actor>): overturned by the owner: DEC-n supersedes DEC-a`
(delegated: `overturned on the owner's delegation, ruled by <who ruled>: DEC-n supersedes DEC-a`);
then § context-engine decision supersede `DEC-a` `DEC-n`. The question stays closed and unblocks
nothing new. A closed question carrying both `answered:` and `agent_decided:` takes no second
answer. To confirm the agent's call instead, § context-engine decision accept `DEC-a`.

**Why:** an answer is a decision in the owner's own words. It is stamped so the words cannot
drift, and closing the question points to the decision rather than burying the answer in a log
line (FRAMEWORK §6.2). A ruling made on the owner's delegation is not the owner's words: inside the
owner's quote, or under `actor: owner`, it would be frozen as owner intent (FRAMEWORK §6.5). A
one-off permission makes no choice for later work to keep, so a decision would only pad the
log; its words still stay where they cannot drift, hashed on the question, and reach
the owner digest through the summary quote.
