LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine session pause

Refused unless this session has an open pause record of its own (§ context-engine pause open): open it
first, so the paused session can be resumed. A session paused with no pause record by an engine
before this check can be neither closed nor followed: a fresh session, not linked to it, carries its
close and names the stranded key in its summary.

1. As for close step 1. You need `rows` and `deferred` (the steps skipped: gate, commit, ...).
2. Replace the stub with:

   ```
   ## <key> · kind: pause

   - **rows:** ...
   - **deferred:** ...
   - **start head:** <the stub's start head, unchanged>
   ```

   Leave out the `start head` line if the stub has none.

**Why:** a session interrupted mid-work still leaves a ledger entry (one per session, no
exceptions, FRAMEWORK §7.1). More than 2 pauses in a row without a close fails G-W2, because
skipped gates and commits pile up.
