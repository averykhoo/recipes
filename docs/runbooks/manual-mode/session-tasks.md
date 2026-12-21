LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine session tasks

`context-engine session tasks <ids>` (over MCP `session_tasks(ids)`), at intake (procedures.md §
Intake, step 7). By hand:

1. Each id must be an existing item of a board kind (a task or a question), and of the form
   capital letters, a hyphen, digits (`PRJ-12`): the `tasks:` line is read back in that form, so
   an id of another form would drop out of the check unseen. For a request with no item yet, file
   a task first (§ context-engine task new). Your session must have an open stub.
2. In your stub, delete any `- **tasks:**` line and add one at the end, with no blank line
   before it: `- **tasks:** <every id named so far this session, first-named first, each once>`.
3. Log `session.tasks` with your key as the id, the ledger as the path and `["tasks"]` as the
   fields. It is not a milestone: leave it uncommitted.
4. To see where they stand (`session tasks` with no ids, and orient, which shows them to your
   session only), read each item's `state`: when every one is `closed`, do the clean close.

**Why:** the clean close fires as soon as every task the owner asked for is done (FRAMEWORK
§6.3), and without a recorded set that is judged from memory. The close
refuses rows that do not name each one (§ context-engine session close, step 3).
