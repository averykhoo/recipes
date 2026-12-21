LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine session abandon

`context-engine session abandon <key> [--force]`, or `session abandon --stale` (every stale
stub; over MCP `session_abandon(key, force, stale)`). By hand, for each stub:

1. It must be another session's `kind: open` stub; never your own (close or pause that instead).
2. Its last activity is the newer of its newest op log line (its `at`) and its newest commit
   whose `Session:` trailer names it (as orient's `last active` shows). It is stale when 3 or
   more `session.close` or `session.pause` lines of other sessions come after that in the op log
   (and, when the last activity is a commit, are no older than the commit; with no op line and
   no commit, no older than its `opened` time). Abandon a stub short
   of that only on the owner's word.
3. Change its heading to `## <key> · kind: abandoned`, keep its lines, and add `- **abandoned:**
   <your key>: never closed or paused; last active <time>, <n> closes or pauses since` (with
   `; on the owner's word (--force)` when it was short of the window), then `- **derived
   digest:** <n> commits with `Session: <key>` (<short hashes, newest first, at most 8, then
   (+<m> more)>); `Closes:` <the ids their Closes: trailers name, or none>; <n> op log lines`.
   The commits are `git log -F --grep="Session: <key>" --format='%h %(trailers:key=Session,valueonly,separator=%x2C) / %(trailers:key=Closes,valueonly,separator=%x2C)' HEAD`,
   kept where the Session trailer is exactly `<key>`; the op log lines are those whose
   `session` is `<key>`. Say `1 commit`, `1 op log line` in the singular, and leave out the
   parenthesis when there are no commits.
4. Its op log lines HEAD lacks are what it left in flight: when there are any, file a baton (§
   context-engine baton add) naming how many and the files they name, to review them and commit
   them with `context-engine commit --sweep`, or undo them.
5. Log `session.abandon` with the stub's key as the id and the ledger as the path, then commit
   it at once (a milestone).

**Why:** a dead session must not look live, and its unfinished work must reach someone (G-W11).
The derived digest keeps what git and the op log can say about it, so a conversation that died
without a close loses only its prose judgement. By the time a stub is stale it was shown to the owner at the start of each of those sessions, so
housekeeping abandons it without asking again; the reply lists each one, so the close digest
can say so. If the owner says a stub's conversation continues here, adopt its key instead (set it
as `CE_SESSION`, or pass it as `session=`) and close it, rather than abandoning it.
