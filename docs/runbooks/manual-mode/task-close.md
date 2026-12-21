LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine task close

A message is required, and the item must be open. **Never close an owner question (`ASK-n`)
this way:** it closes only on the owner's answer, through `ask answer` (FRAMEWORK §5.3); if the
owner answered "later", use `ask later`. Set `state: closed`, `status: deprecated`,
`closed: <key>`, `moved`, `updated`. Append `- <key> (<actor>): closed: <message>` to `## Log`.
Do not move or rename the file.

**If the item carries `review:`**, first check its `## Design review` as in `task promote`; if a
check fails, fix the review, do not close. Then copy each `- residual:` line into the register
(`[working] register`; the kit's default is `docs/invariants.md`). Skip a residual already there
with the same risk text and the same task id in its `from:` line. Create the file with the
heading `# Residual-risk register` if it is missing. Each entry takes the register's next id:
the prefix its entries use (all one prefix: with two, stop and rename them to one by hand, each
keeping its number), or with no entries the prefix of the last id a `register.append` line of the
op log names, or with neither `RISK`; and the number one above the highest in the file and in any
`register.append` line, whatever the prefix, so a number is never reused,
after one blank line:

```
## INV-<n>: <the risk text>

- **affects:** <the line's `affects` field, else the review's `affects:` line>
- **why not eliminated:** <its `why`>
- **control:** <its `rung`>: <its `control`>
- **from:** <task id>, session <key>
```

Log one op line per close that added entries: `op: register.append`, `id` the task, `path` the
register, `fields` the new register ids. With residuals and no register configured, stop: configure
one first.

**Ask, before every close, whether the work left a residual risk** (a risk that was not
reasonably practicable to eliminate, FRAMEWORK §7.4), reviewed item or not, and state the
answer (`--residual`, repeatable): `none`, or one line per risk in the form `<risk> | rung:
<reduce|collective|individual> | why: <why not eliminated> | control: <the guard or rule> |
affects: <who>`, each on one line. Check each line as a design review's `- residual:` line is
checked (a rung other than `eliminate`, a `why`, a `control`, no other field) plus an `affects`;
refuse `none` given with a risk, and refuse `none` for an item whose design review lists a
`- residual:` line (its risks are filed at this close, so the answer is not "none": close without
`--residual`, or state only the risks the review does not list). File each risk as above, with the
review's, its own `affects` in its entry, creating the register on first use. Append the answer
to the close's `## Log` line as a second line, indented two spaces: `residual risk: <the register ids
filed>`, the review's included, then `; already in the register: <ids>` for each of this task's
risks (the review's and those stated) that an earlier close filed, the part before it left out
when nothing new was filed; or `residual risk: none`. A close that states nothing and has no
risk of this task's to name writes no such line, so the record tells a question skipped from a "none"; where a register is configured and the item
carries no `review:`, the engine's reply says the risk was not stated. A risk missed at close goes
into the register by hand, as above.

**If the item is labelled `hazard`** (its `labels` hold `hazard`, in any case: a suspected,
unconfirmed hazard, FRAMEWORK §7.4), refuse the close unless it states a resolution: a risk line
(the hazard is confirmed: file it as above), `none` (it was fixed or dismissed: the message names
the fix's commit or why it is dismissed), or a design review that lists a `- residual:` line. A
housekeeping close (§ hk close) is refused the same way: housekeeping never resolves a hazard.

**If the item carries a `## Kill bar`** (a bar written before a run, saying which measure and
which threshold fires it), the close must give a verdict against it, `--verdict "<outcome>:
<evidence>"`, its outcome one of `KILL` (the bar fired), `PASS` (it did not) or `VOID` (the run
cannot judge the bar, e.g. an invalid measurement), then a colon and the evidence (a results
file and its section). Without a bar, or with an empty one, refuse a verdict: write the bar first
(§ task section), before the run, so its op line shows it came first. A heading that differs
from `## Kill bar` only in case or spacing (`## Kill Bar`) is not read as no bar: stop, and move
the bar under `## Kill bar`. Add the verdict to the
close's `## Log` line as a second line, indented two spaces, `verdict against the kill bar:
<verdict>` (before any `residual risk:` line), and to the close commit's body as a paragraph
`Verdict: <verdict> (against <id>'s ## Kill bar)`, before the `--body` text.

**If an ACTIVE-PLAN doc names the item** (a doc G-D4 reads, `[guards] liveness` or `history`,
whose liveness is ACTIVE-PLAN and whose first `liveness_lines` lines name it) and every other
board item named there is closed, stop: freeze that doc first (§ doc freeze), then close. The
engine refuses the close until then, and names each such doc; with `[guards] off` naming G-D4 it
does not check.

**If the item was at NOW**, count the open items at NOW once it is closed. If NOW holds fewer
than its cap (`[working.caps]`, 1 by default) while any item not at HOLD stays open, G-W5 is red
from now on: tell the owner, naming the NEXT items (or saying NEXT is empty), and ask which one to
promote (§ task promote) before you run the gate. Do not pick it yourself. The engine closes
anyway and says the same at the end of its reply to the close. It says nothing when NOW is still at or
over its cap (G-W5's own remedy applies then) or when `[guards] off` names G-W5.

**Last, commit: a close is a milestone** (§ What every write does, **Commit the write**): the
item, the register if it changed, the op log and what was still uncommitted, at once. The message: the
title `<id>: close; <message>` (its first line, cut at a word with `...` to fit 72 characters);
then `Ops: <op> <id>, ...` naming the op lines it carries, when there is more than its own; then
the whole message, if the title cut it or it runs over a line; then the `Verdict:` paragraph, if
the close gave one; then the body given with `--body`
or `--body-file` (the `Sabotage:` lines [sabotage.md](../sabotage.md) step 5 asks for, and any
receipts); then the `Also carries ...` paragraph when another session's lines go in; then one
trailer paragraph, `Closes: <id>`, `Session: <key>` and `Co-Authored-By: <name> <email>` (§ What every write does, **Commit the write**, says which; none for a person). Close a task once its work is committed,
so these lines follow the work they describe. If a close is
refused after its write was made, that write is committed without `Closes:`.

**Why:** closed items stay in place as records, so links never break. `status:
deprecated` is the OKF view of the same fact (G-W4). The message says why, e.g. `done in <commit>`.
A question closed by `task close` would carry no decision in the owner's words, and the agent
would in effect have answered its own question (FRAMEWORK §5.3).
The residuals move to the register at close because that is when the design is final, and the
register is what the next owner of the work reads (P17, FRAMEWORK §7.4; G-W13 checks it).
Every close states its residual risk, `none` included, so the record tells a risk judged absent
from a question never asked (an adopter's six closes filed none, and nobody could say which).
A verdict is linked to the bar written before the run, so a bar on record cannot be quietly
skipped at the close. A bar rewritten or emptied after the run is not refused (an open item's bar
is corrected before its run, and the engine cannot tell before from after); its `section` op line
shows when, and the reviewer reads it.
A plan that names the item is frozen before the close, not after: G-D4 turns red on an
ACTIVE-PLAN doc once every item it names is closed (FRAMEWORK §6.7: it freezes when its item
closes), and a freeze is the session's own step with no owner call in it, so the close refuses
until it is done, and the freeze goes into the close's commit.
An empty NOW is reported at close, not refused: refusing would block a close the owner wants,
and the next NOW item is the owner's call; if it were reported only at the next gate, it would
turn the gate red before anything could be committed.
The close is a commit of its own because finishing a task is the step a reader of the history
looks for: `Closes:` names the task in the commit that finished it (FRAMEWORK §6.10), and
[sabotage.md](../sabotage.md) puts the `Sabotage:` lines in a commit message, which is the close's.
