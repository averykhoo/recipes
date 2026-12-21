LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine session close

The close in one call: steps 1 to 3 check everything before anything is written, then step 4
runs the close housekeeping, step 5 writes the entry, step 6 the banner when one was given, and
step 7 reads the board the close leaves.
The engine makes them one commit; by hand, commit them together at the end.

1. Your stub must exist and still say `kind: open`. A session closes or pauses only once. The
   entry you write must add no G-D1, G-D5 or G-D8 failure to the ledger (as § context-engine
   banner set, in its step 4, does for the banner).
2. You need: `rows` (the items you touched, not empty); a summary of 1 to 7 lines (the owner
   digest); a `guards` receipt (gate and lint results, verbatim); a `read` receipt (what you read
   to start work). `asked`, `pushed`, `ci` and `Still owed` are optional; an empty `Still owed` is
   written as `nothing`. Unless `[working] gate_receipt` is `''`, the `guards` text must match it (by
   default the kit's pattern), joined onto one line: the gate's pass count (`1112 passed`), or
   that it was not run and why. Where `[gate] require` is set, it opens with its tier, lowercase:
   `whole:`, `targeted:`, `red:`, `partial:` (each followed by text) or `not run`; the pattern is read
   on the text after `whole:` or `targeted:`, and a `red:` or `partial:` receipt needs only its first
   clause (up to the first `;`). It must not carry `whole gate last green at`: step 5 adds that.
3. Check the asked ids: the ids your `asked` text opens with (ids separated by commas, spaces, `and` or `..`, each
   optionally followed by one bracketed note, up to the first other word: `ASK-5, ASK-6 raised in chat` names both; a text that opens
   with any other word, `none raised: ASK-30 ...`, names none) **plus** those in the stub's
   `- **asked:**` line (written by `ask raised`). Together they must name every open owner question at NOW or
   NEXT, and every overdue one. A question is overdue if `last_asked` is empty, or at least 5
   closes/pauses have happened since it, or it is at least 7 days old. The receipt written is your
   `asked` text if you gave one, otherwise the stub's line.
   Then the stub's `- **granted:**` line (written by `ask answer --grant`), if any: it becomes
   the `granted:` receipt, and your summary, its lines joined with runs of whitespace read as one
   space, must contain each named question's `## Grant` words read the same way; stop otherwise,
   and add a line like `ASK-n granted: "<words>"` yourself.
   Then the stub's `- **decided:**` line (written by `ask decide`), if any: it becomes the
   `decided:` receipt. Each id on it must carry `agent_decided: {decision: DEC-n}` (stop otherwise:
   restore it from git), and your summary must have, for each, some one line that names both ids
   (a line may name several pairs): stop otherwise, and add a line like `ASK-n decided by the
   agent as DEC-n (overturn: ask answer ASK-n)` yourself, one per question.
   Then the agent calls a reviewer accepted this session: read the `accept` lines of the op log whose
   `session` is yours and whose `actor` is not the owner's (`human:<id>`), take each id they name that is
   an agent's call (not the owner's own decision), once each (an id accepted and then marked BUILT counts
   once), and write their count as the `accepted:` receipt, `<N> by <their actors>; <F> flagged in the
   summary, <S> silent`. A call is *flagged* when some summary line names its id, apart from the line
   that gives the silent count; the rest are *silent*. The engine cannot see the conversation, where a
   flagged call is raised with the owner, so the receipt does not prove it was. When S is above 0, stop
   unless some summary line holds `<S> accepted silently` (it may share a line with other text): add a line
   like `<S> accepted silently by the arbiter (DEC-n..m)`; or name a call's id in a line of your own, which
   flags it. Leave the receipt out when N is 0.
   Then check the stub's `- **tasks:**` line (written by `session tasks`): your `rows` must
   name every id on it, closed or not, with how it ended.
   Then `pushed`, if given (a push orient flagged as made while no session was open; a pushed close
   commit is not flagged, orient reads its `Session:` trailer): before its
   first colon, one or more hashes, comma- or space-separated, each 7 to 40 hex characters that
   `git rev-parse --verify <hash>^{commit}` resolves; after it, a note (what was pushed, and
   whether the gate ran first). Stop otherwise. Write it with its whitespace collapsed.
   Then `ci`, if given (the verdict on the push orient lists as owed): as `pushed`, and its note opens
   with `green` or `red`, then the run's id or URL, or `by hand` where the repo has no CI
   (procedures § Push and CI, Without CI). Stop otherwise.
   Then the tier, where `[gate] require` is set (the close tier): stop if the receipt opens with none. Read
   `gate status --require <scope>`: covered is `whole`; a `--tests` line covering it (a gate with
   no parts) is `targeted`; the newest run on the scope's id FAILED is `red`; else `partial`. Stop
   unless the receipt's tier is that one. For `not run`, `git log -F --grep "Session: <key>"
   --name-only` must list no path in the scope (stop otherwise: close `targeted` or `partial`). For
   `red` and `partial`, a Still owed line must hold the receipt's first clause and an open `whole gate`
   baton of this session must exist (`context-engine baton add "whole gate: <clause>" --why "<why>"`).
   Then the count: `grep -n "  - guards:" <ledger>`, newest close first: count each `targeted`, `red`
   or `partial`, skip `not run`, stop at the first `whole:` or tier-less one. The close itself counts
   when it is not `whole` or `not run`. Nothing is refused for the count; at or past `[working]
   whole_gate_every` (0 is off) see step 5a.
   Then the banner. **Only if one of its durable lines changed** (FRAMEWORK §5.1: never for
   what orient generates), you have a new banner and the hash `banner show` gave you: do §
   context-engine banner set's steps 1 and 4 now, and stop if either refuses; the receipt is
   `banner: set`. If the banner's key is this session's (you did § context-engine banner set
   before the close), the receipt is `banner: set` too. Otherwise the receipt is `banner: kept
   <the banner's key now>`, and in either of those two cases stop if the kept banner names a closed item
   (G-W14, as § context-engine banner set's step 4: pass the banner without those lines); with no `## Banner (<key>)` heading at all, stop: the first close
   writes the first banner (`--seen none`). And stop if no `kind: close` entry in the ledger
   says `banner: set` or `banner: kept <the banner's key now>`: the banner predates the receipt
   and may still hold lines orient now generates, so cut it to its durable lines and write it
   (`banner: set`) this once.
4. Unless told to skip it (`--no-housekeeping`), do § context-engine hk run's close phase, and
   note its count line (`hk run close: <n> writes, <m> op log lines`) as the `housekeeping:`
   receipt. Outside a git checkout with history, skip it and write `hk run close not run: no git
   history here (run `hk run close` once there is)`.
5. Replace the stub's text, keeping its position, with (bullets wrapped at 100 columns,
   continuation lines indented):

   ```
   ## <key> · kind: close

   - **rows:** PRJ-8 (runbook written); STORY-11 (amended)
   - **receipts:**
     - guards: whole: `<gate>` green, N passed; context-engine lint: ...; whole gate last green at g1/code:<16 hex> (commit <sha>, <when>)
     - read: ...
     - asked: none open
     - granted: ASK-9
     - decided: ASK-10
     - accepted: 3 by claude-code/fable; 1 flagged in the summary, 2 silent
     - housekeeping: hk run close: 0 writes, 0 op log lines
     - banner: kept 2026-10-08d
     - pushed: 5c61449: main to origin, gate green first
     - ci: 5c61449: green, run 123
   - **summary** (the owner digest):
     - one line per point, 1 to 7 of them
   - **Still owed:**
     - nothing
   - **start head:** <the stub's start head, unchanged>
   ```
   Leave out the `asked:` line if it is empty, the `granted:` and `decided:` lines unless the stub has one, the `accepted:` line when no non-owner accepted an agent's call this session, the `pushed:` line unless a push is recorded, the `ci:` line unless one is given, the
   `housekeeping:` line if step 4 was skipped
   on request, and the `start head` line if the stub has none.
   A follow-up session's stub carries `- **follows:** <key>` (a continuation's, `- **continues:**
   <key>`): keep it as the entry's first bullet, above `rows` (a pause keeps it the same way).
   A stub's `- **tasks:**` line goes next, after `follows` and above `rows` (a pause keeps it
   the same way).
   Op log: `session.close`, fields `["kind"]`.
   With a tier, end the `guards` receipt with the phrase `; whole gate last green at <id> (commit
   <sha>, <when>)`, copied from `gate status`'s covered line for the scope (the newest whole-green
   id), else from the previous close's receipt, else `; whole gate last green at unknown`.
5a. At or past `whole_gate_every` (the count of step 3, this close included, unless it is `whole`):
   add the Still owed line `whole gate owed: <n> code closes since the last whole-green
   close (...), at or past [working] whole_gate_every = <N>: run `context-engine gate run --detach`,
   then close `whole``, and say so in the owner digest. No baton, nothing refused. A `whole` close:
   `baton done <id> --evidence "whole gate green at <id> (close <key>)"` for each open baton whose
   title starts `whole gate`.
6. With a new banner, do § context-engine banner set's steps 2, 3 and 5, under your session
   key.
7. Last, count the open board items and those at NOW, as the close leaves them (step 4 may have
   closed one). If NOW holds fewer than its cap (`[working.caps]`, 1 by default) while any item not
   at HOLD is open, G-W5 is red: the close stands (a warning, never a refusal), but say so in the owner
   digest, with G-W5's message, naming the NEXT items (or saying NEXT is empty), and ask the owner
   which one to promote (§ context-engine task promote). Do not pick it yourself. The engine says
   the same at the end of its reply's first line, after `WARNING:`, whoever emptied NOW; it says
   nothing when NOW is at or over its cap, when nothing but held (HOLD) items is open, or when
   `[guards] off` names G-W5.
8. Only when `[working] question_index` is set: publish the index again, as § context-engine
   session start step 5 does, so a question raised this session stops reading as overdue to the
   other repos. A failure here never undoes or refuses the close; the reply adds the same warning.
9. Last of all, where `[gate] require` names a scope with `readers` (and no `[gate.parts]`) and
   step 2's run covers that scope's code: `gate run --readers`, since the close's own writes (the
   ledger entry, the banner, housekeeping's) moved the readers' id. The engine does it after its
   last write and the commit the policy makes, with the engine lock let go (so no other session's
   write waits on the test run), and ends the reply's first line with `gate readers green ...`; red
   gives `WARNING: gate readers
   RED`, which the close survives: say so in the owner digest and fix before the push. When the code is
   not covered (a `partial`, `not run` or `targeted` close), or the scope names no readers, nothing is run. A write
   after the close (a `banner set`, a hand edit) moves the id again: `gate status --require <scope>+readers`.

**Why:** the close is what the next session trusts. The receipts prove the gate ran and say
what was read. The asked check stops owner questions going unraised for days (G-W6, G-W8). The 7-line cap keeps the digest something the owner will actually read (FRAMEWORK §5.6).
One call that checks first and writes last is what makes a close cheap enough to make after
every reply; the banner is left alone unless a durable line changed, because orient
reads the rest from the records, and the `banner: kept` receipt is what lets G-W1 tell a close
that kept the banner from one that forgot it. An empty NOW at the close is a warning, not a
refusal: a close once everything asked for is done is legitimate, and the next NOW item is the
owner's pick, so the close only makes sure the owner hears of it.
