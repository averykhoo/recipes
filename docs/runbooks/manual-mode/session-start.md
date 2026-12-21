LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine session start

1. Read the newest key in `docs/ledger/session-log.md`. Entries are `## <key> · kind: <kind>`,
   newest first. Also read the banner key in `HANDOFF.md`'s `## Banner (<key>)`.
2. Take the larger of the two. If it is from an earlier day than today, the new key is today's
   date + `a`. Otherwise it is that key + 1 letter.
3. Insert a stub as the **first** entry, straight after the preamble's `---` line, followed by
   its own `---` separator:

   ```
   ## 2026-10-08e · kind: open

   - **opened:** 2026-10-08T19:02:11+08:00 by claude-code/<model-id>
   - **start head:** <git rev-parse HEAD, the full hash>
   ```

   Read HEAD in the same step as the key (step 1), before anything else is committed. Outside a
   git checkout, or before its first commit, leave the `start head` line out.
   **A follow-up session** (`--follows <key>`: it fixes or finishes what a closed session left)
   first checks that `## <key> · kind: close` is in the ledger, and stops if the entry is
   missing or of another kind (an open session is worked in, a paused one resumed, an
   abandoned one's baton done). Its stub then carries `- **follows:** <key>` between the
   `opened` and `start head` lines. Never edit the closed entry. Your close or pause later keeps
   the `follows` line, first in the entry, above `rows`.
   **The next turn of a conversation** (`--continues <key>`: the owner replied after that
   session's eager close) does the same with `- **continues:** <key>`: the same check that the
   entry is `kind: close`, the same place in the stub, kept the same way. A session carries one
   of the two links or neither, never both.
4. Leave it uncommitted: a session start is not a milestone, so it stays uncommitted and goes
   into the next commit, yours or another session's (§ What every write does, **Commit the
   write**).
5. Only when `[working] question_index` is set (an absolute path or one starting `~`; unset, skip
   this step and write nothing outside the repo): publish this repo's open owner questions to the
   cross-repo index (FRAMEWORK §5.6), best effort. Write `<index stem>.d/<folder>-<first 8 hex of
   the sha256 of the resolved root, as a `/` path>.json` beside the index, through a temp file in the
   same directory and a rename: `{"repo": <folder name>, "root": <root>, "generated": <time>,
   "session": <key>, "engine": <version>, "overdue_days": <`ask_overdue_days`>, "questions":
   [{"id", "title", "pri", "last_asked", "overdue"}]}`, one entry per open question (§ context-engine
   session close step 3 says when one is overdue). Then rewrite the index file the same way: a header
   saying it is generated, disposable and for agents, that each repo's board is the source of truth,
   then per repo, sorted by name, one `## <repo> (<root>; as of session <key>)` heading and one line
   `- <id> (<pri>): <title>; last asked <key or never>[; overdue]` per question (`none open` for
   none), from every shard in the directory whose root still exists and which parses. If any write
   fails, skip it and carry on: it refuses nothing, takes no lock and logs nothing. The engine
   adds `warning: question index not written (<reason>)` to its reply.

`HANDOFF.md` may be missing, or have no `## Banner (<key>)` heading yet (before the first clean
close): then no banner key counts in step 2, and nothing refuses (`orient` says `no banner`,
`banner show` gives hash `none`, and the first close, given a banner with `--seen none`, writes
the heading).

The engine re-renders the whole ledger on every write: the preamble ends in a `---` line, entries
are separated by a blank line, `---` and a blank line, and the last entry has no `---` after it.
Match that by hand.

**Why:** two sessions minting a key at the same time could otherwise collide. The stub reserves
the key the moment it is minted, shows the session is live (`orient` lists open stubs), and
leaves evidence if the session dies (G-W11) (FRAMEWORK §5.5 rule 1). The banner key
counts too, because a session may have written the banner before its ledger entry. The start
head is where this session's reconciling of foreign commits ends and the next session's begins
(procedures.md § Reconciling foreign commits). The ledger is append-only, so a closed session is
never reopened: a follow-up links back to it with `follows`, and reads what it left (its rows,
digest and still-owed lines, which orient shows) before starting. A continuation links back with
`continues`, so a design conversation is a thread of short sessions, each closed eagerly, rather
than one session left open that looks live after it dies (G-W11); follow the `continues:` links
back to read the thread. The index (step 5) is a snapshot each repo publishes of its own board, and
every reader reads snapshots only, never another repo's board or config (which may be another
engine version's); one file per repo means two sessions in different repos never overwrite each
other's section, and the write is best effort and off by default because it lands outside the
repo, which is the owner's to allow (FRAMEWORK §5.6).
