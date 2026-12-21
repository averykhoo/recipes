LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine orient

Read and report, in this order, in at most 6000 bytes in total (`orient_max_bytes`), counted as
UTF-8 with LF line ends. Every part shown keeps its heading, but for one (below); a part said to
come only when something holds is left out, heading too, when it does not, and says whose bytes
its own come with. The bytes go first to parts 0, 2, 3 and 5, which a session must act on, then
to 4, then to 6 and 7, then to the banner (1), and the `Last close` part (3) takes what is left;
so cut that part first, and leave it out, heading too, when even its heading and cut note would
cut the banner; then cut the banner. Cut a part between items (a line and the indented lines
under it) and end it with a note naming the command that lists the rest (`banner show`, `baton
list`, a `grep` of the ledger for `kind: open`, `task list`, `task show <id>`, `register show
--engine`, and for each part below that comes only when something holds, the place it names):

0. only when G-D0 fails (§ lint), and `[guards] off` does not name it: a `Contract: fix this
   first` section, one line per failure with its remedy;
1. the banner (`HANDOFF.md` § Banner), headed `Banner (<key>)` with the banner's key, or headed
   `Banner` alone with the body `no banner` when there is none;
2. open batons and pauses (`docs/working/`, `state: open`), headed `Batons and pauses: do these
   first`: your own session's first, then pauses before batons, each pause with its resume step
   and branch; say `none` when there are none;
3. other sessions with an open stub in the ledger, headed `Other open sessions: show the owner,
   one line each`, which the session then shows the owner, one line each (`procedures.md` §
   Session start): the key, its `opened` value, and `; last active <time> (<what>)`, the newest
   of its op log lines (`op <op>`, by its `at`) and of the commits whose `Session:` trailer names
   it (`commit <sha>`, by committer date), so a session that died without a close shows how long
   it has been quiet; say `none` when there are none; a stub with a `follows:` line adds `;
   follows <key>` after its `opened` value; a stub with a `continues:` line adds `; continues
   <key>` the same way;
   then, only when your own stub carries `follows: <key>`, a `Follows <key>: what it closed
   with` part (its bytes come with part 4's): `- rows: ...` from that closed entry, then one
   `- digest: ...` line per summary item and one `- still owed: ...` line per `Still owed` item;
   or, when it carries `continues: <key>`, a `Continues <key>: what it closed with` part, the
   same lines after a first `- thread: <oldest> > ... > <key> > <your key>` line (follow each
   entry's `continues:` back, at most 30 keys);
   then, unless the newest `kind: close` entry is the one that part shows, a `Last close <key>:
   what it closed with` part with the same lines for it (its `- thread:` line only when it
   continued one; its bytes come after the banner's, as the ledger holds it whole): the close's
   digest is read here, not copied into the banner;
   then, only when your own stub carries a `tasks:` line, a `Tasks the owner asked for: close
   when every one is closed` part (its bytes come with parts 0, 2, 3 and 5's): one `- <id>:
   <state>` line per id the line names (`missing` when no record has the id), then `- <n> of <m>
   still open`, or `- every one is closed: do the clean close now`; the rest is `session tasks`;
4. board items at NOW and NEXT (as `context-engine task list`), headed `Board: NOW and NEXT`; say
   `empty` when there are none;
   then, only when a re-rank is due (§ The last rerank), a `Rerank due: tell the owner` part:
   one line per reason, then where the re-rank is (`procedures.md` § Rerank);
   then, each only when it has a line, in this order:
   - a `Next work waits on parked items: tell the owner` part (its bytes come with part 4's):
     for each open NOW or NEXT item, and each board id on a banner line holding the word
     `next`, whose `deps` names an open SOMEDAY or HOLD item, `- <id> (<pri>, named next in the
     banner) waits on <dep>, which is SOMEDAY (parked): drop the dep, promote it, or re-rank <id>`
     (for a HOLD dep, `which is HOLD (held)`; the `, named next in the banner` only for a banner id); the rest is `task show <id>`;
   - a `Plans to freeze: their items are closed` part (its bytes come with part 4's; off
     with G-D4): each ACTIVE-PLAN doc G-D4 reads whose named board items are all closed, with how
     to freeze it: `doc freeze <path>`, or, when it has a `[guards] liveness_given` entry, that
     entry set to FROZEN; the rest is `lint` (G-D4);
   - an `Unspecified stories and the items G-T1 counts` part (its bytes come with parts 6
     and 7's; off while `[guards] stories` is unset): each `story_status: unspecified` story,
     with the open board items naming it, which G-T1 counts (check one is the task to specify
     it), or saying no open board item names it (G-T1 is red: `task new` the work to specify it);
     the rest is `lint` (G-T1);
   - a `Housekeeping owed` part (its bytes come with part 4's): a line counting the stale `kind:
     open` stubs, with their keys (your own included, since the hook holds no key: if one is
     yours, `session touch`), a line counting the open questions an `asked` receipt opens with more
     newly than their `last_asked` (only with a question kind), then a last line saying to run
     `hk run start`; the rest is `hk run start --check`. It only shows what is owed: the session
     runs it (procedures.md § Housekeeping, at session start);
   - a `Foreign commits to reconcile` part (its bytes come with parts 6 and 7's): the
     foreign commits of your session's range, less those a `kind: foreign` entry names (none
     without a key), then those of the newest five abandoned sessions' ranges, at most 8 lines a
     range and then `- (+<n> more in <whose>)`, each `- <sha7> <subject> (<author>; <whose>)`,
     `<whose>` being `this session's range` or `abandoned <key>'s range`; the rest is
     `procedures.md` § Reconciling foreign commits;
   - the `Templates still unfilled: ask the owner` and `Charter unconfirmed: ask the owner`
     parts (described below);
   - a `Deprecated config: tell the owner` part (its bytes come with parts 6 and 7's):
     one line while `[working] decision_index` is set, saying the engine no longer writes a
     decision index: delete the key from `context.toml`, and `git rm` the index file when it
     exists; `decision index` prints the listing and `site build <dir>` publishes it; the rest is
     FRAMEWORK §6.5. It also holds the OKF notices (G-D14): a `types` entry or records still in
     a shape OKF v0.3 deprecates (a list-valued `superseded_by`), with the remedy, until 0.7;
   - an `MCP server not seen: the plugin is recommended` part (its bytes come with parts 6 and 7's): one line
     while `<lockfile dir>/mcp-seen` (by default `.context/mcp-seen`) is absent, naming the
     `claude plugin install context-engine@context-engine --scope local` command and the restart, and saying the CLI carries every operation without it; when Claude Code's settings enable the plugin (an `enabledPlugins` entry `context-engine@<marketplace>` set `true` in the repo's `.claude/settings.local.json`, else `.claude/settings.json`, else the user's `settings.json`; the first file naming it decides), the part is headed `MCP server not seen: plugin enabled, not called yet` and its line says no tool of it has run yet, names no install command and never `claude mcp add`; none when the lockfile sits at the repo root; the rest is kit README § 1. By hand: `ls
     .context/mcp-seen`;
   - the `Upstream` part (described below);
   - the `CI verdict owed` part (described below);
5. owner questions to raise now, headed `Raise in chat now, one line each`: open at NOW or NEXT,
   or overdue (see session close step 3); say `none` when there are none;
   then, only when `[working] question_index` is set and another repo's shard in the index's
   `.d` directory holds an overdue question (its bytes come with parts 6 and 7's), headed `Other repos'
   overdue questions: one line to the owner`, with one line and no question text: `also N overdue
   questions in other repos: <repo> <id>, <id>; <repo> <id>` (`question` when N is 1), cut after 8
   ids with `(+k more: <index path>)`, and `; k shards unreadable` when any shard did not parse or lacked
   its keys. Read each `*.json` there by hand; leave out this repo's own shard (its `root` is this
   root) and a shard whose `root` no longer exists. A question counts as overdue when its `overdue`
   is true, its `last_asked` is empty, or its `last_asked` day is at least the shard's `overdue_days`
   before today (a shard ages between its repo's sessions, so the days rule is applied again here).
   Tell the owner that line in chat (procedures.md § Session start, step 3). It names counts and ids
   only: those questions are answered in their own repos.
6. the NOW item's brief, `## Traps` and `## Read first`, headed `Top item: <id> <title>` (with no
   NOW item, headed `Top item` with the body `no NOW item`, and `: rerank due (above)` after it
   when a re-rank is due);
7. in a repo whose `[working] register` is not the engine's own `REGISTER.md`: one line,
   `Engine register (<version>): context-engine register show --engine`.

Two parts ask the owner for what bootstrap left unfilled (their bytes come with parts 6 and 7's),
each only when it has a line. `Templates still unfilled: ask the owner`: a line for the charter
(`[guards] charter`, else `docs/charter.md`) and one for the criteria file (`[working] criteria`,
else `docs/criteria.md`) when it is still the kit's template whole, or when it still holds one of
the template's `*(...)*` placeholders, naming each (kit README § 2a). `Charter unconfirmed: ask
the owner`: one line while the charter's frontmatter says `charter_status: unconfirmed`, an
agent's reconstruction (off while `[guards] charter` is unset or G-I1 is off): bring it to the
owner as an owner question, record the answer as a decision, then set `charter_status:
confirmed` (FRAMEWORK §3.1, §11.4). Lint fails neither, since every repo starts from the
templates and a migrated one from an unconfirmed charter, so orient asks at every session start
until they are done.

Where a branch has an upstream, the `Upstream` part (its bytes come with parts 6 and 7's): `- HEAD
is <a> commits ahead of <upstream> and <b> behind (as of the last fetch)` (`git rev-list
--left-right --count HEAD...@{upstream}`), then the newest `update by push` entry of `git reflog
show --date=iso-strict <the upstream's full ref>`: `- the last push to <upstream>: <short sha>, at
<time>` when an open session's window (its `session.start` op line to its close, pause or
abandon) holds that time, or the line saying it came while no session was open, with its
`--pushed` remedy. Once a `kind: close` entry's `pushed:` receipt names a prefix of that commit's
hash before its colon, it reads `- the last push to <upstream>: <short sha>, at <time> (while no
session was open; recorded in <key>'s close)`, naming the newest such close. When the pushed
commit's last paragraph (never its title) has a `Session:` trailer naming a `kind: close` entry, the
push is that session's close commit, pushed after its close: `- the last push to <upstream>: <short
sha>, at <time> (the close commit of <key>)`, the first such trailer winning, and it needs no
receipt.

The `CI verdict owed` part, right after `Upstream` and only then: when the newest push has no
`kind: close` entry whose `ci:` receipt names a prefix of its hash before the colon, `- CI verdict
owed for <short sha> (the last push to <upstream>, at <time>): find its runs by that hash, tell the
owner, and record it in this session's close: `session close ... --ci "<sha>: green|red, <run>"`; a
red run is fixed by a session started `--follows <key>``, `<key>` being the session whose close
commit was pushed (else `<the key of the session that pushed it, if one did>`). A `red` receipt clears the line as a
`green` one does.

**Why:** one bounded read at session start replaces opening a dozen files. The
order is the order of urgency: a contract that did not load, then work carried over from earlier sessions and live sessions,
then new work; the banner leads as the context for the rest, but it is cut before any part but
`Last close`, so a long banner never hides what the session must act on, and a past digest the
ledger holds never hides the banner's durable lines. A `SessionStart` hook runs it in an adopted repo (kit README § Hook), with no
session key; a failing hook is silent, so a session that finds no orient output in its context
does this by hand.
