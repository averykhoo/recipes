LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-hk.md](about-hk.md) first.

### context-engine hk close

`context-engine hk close <id> --commit <sha>`, `hk close <id> --ledger <key>`, or `hk close
--scan` (MCP `hk_close(id, commit, ledger, scan)`). Closes an open item only on recorded
evidence. By hand:

1. **A commit:** it must be in HEAD's history (`git merge-base --is-ancestor <sha> HEAD`), and
   git must read `Closes: <id>` in its trailers: `git log -1
   --format='%(trailers:key=Closes,valueonly)' <sha>` names it (a `Closes:` line outside the
   message's last paragraph is not a trailer). Refuse it if the item was already closed in that
   commit's own tree (`git show <sha>:<the item's path>` says `state: closed`: it is the item's
   own close commit, and the item was reopened since), or if the item's `## Log` already cites
   the hash (it was closed on it and reopened since, or a comment named it: either way it is not
   new). The message is `done in <short sha> (its
   `Closes: <id>` trailer, checked in git)`.
2. **A ledger entry:** the session `<key>`'s entry must be finished (not `kind: open`) and its
   `rows:` must say `<id> (closed`. Refuse it if the item's `## Log` has a `closed:` line from
   `<key>` (it was closed then and reopened since) or a `reopened:` line from a later session: a
   reopen outweighs the old rows. The message is `closed in session <key> (its ledger entry's
   rows name it closed)`.
3. Then do § context-engine task close with that message, logging the `close` line with
   `"mechanical": true`. Never an owner question: it closes only on the owner's answer.
4. **`--scan`:** `git log -F --grep=Closes: --format='%H %(trailers:key=Closes,valueonly,separator=%x2C)' HEAD`;
   for each open task (not a question) a trailer names, try its commits newest first by step 1,
   and close on the first that holds. List each one no commit could close, with why.

**Why:** no tool closes on its own judgement: calling a close "mechanical" would only hide that
someone decided it. A commit made outside the engine that finished an item carries `Closes:
<id>` (FRAMEWORK §6.10 item 1), so the engine checks git, not the caller's word, and G-W9
re-checks it in the stored files. Anything else housekeeping would close is proposed to the
session, which closes it with `task close` as its own judgement.
