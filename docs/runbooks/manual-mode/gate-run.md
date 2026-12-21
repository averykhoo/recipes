LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-gate.md](about-gate.md) first.

### context-engine gate run

`context-engine gate run [--readers|--tests <id>...|--push [--fresh]] [--detach]` (CLI only). By hand: compute every id; run `[gate]
command` from the root (`{python}` is the engine's interpreter; with `--readers`, every scope's
readers appended to it, and only the `+readers` ids), its output to a log file; compute the ids
again. Append one JSON line to `[gate] ledger` (default `.context/gate/runs.jsonl`): `started`,
`seconds`, `status` (`PASSED` on exit 0, else `FAILED`; `INCONSISTENT`, with empty `scopes`, when
every id moved during the run), `exit`, `part` (`all` or `readers`), `command`, `args` (the
readers appended), `scopes` (id name -> id, only the ids that did not move), `moved` (the names
of those that did, when any did), `log`, `head`, `session`, `actor`, and `run` (the run's id, the same for every line one run appends). The ledger must be
gitignored and untracked (a fresh directory gets a `.gitignore` of `*`). Before starting, check no
other gate run is going in this working tree (the engine holds an OS lock on `run.lock` in the
ledger's directory; by hand, ask the other sessions and look for a running gate process); do not
start a second one, and do not wait on it: run `gate status` when it ends.

With `[gate.parts]` (`gate run [--part NAME]... [--stale]`): do the above once per part, in
declared order, with the part's `command` (run with `CE_GATE_PART` set to the part's name, so
the scope guard checks it against the part's scope) and every id; `part` is the part's name and
`args` empty. Go on past a part that fails, and append each line as its part ends. `--part` runs the
parts named; `--stale` runs only the stale ones (as § gate status), and none when none is stale.

With `--tests <id>...` (no parts; `[gate] require` set; ids are pytest node ids or paths that exist in the repo, none starting with `-`; not with the flags above): run `command` with the readers, then the ids, appended; compare only the
`require` scope's id and the `+readers` ids before and after; append one line: `kind` and `part` `tests`, `tests` the ids as given, `args` the readers then the ids, `scopes` only the `+readers` ids that did not move, `tested` `{<require>: its id}`
(`{}`, and `INCONSISTENT`, when it moved), the rest as above. It is never in `scopes` under a scope's own name, so it covers no scope, `gate status --require <scope>` or push: only a commit takes it (§ context-engine commit).

With `[gate.push.<name>]` (`gate run --push [--fresh]`): a push check tests the *commit*, not the
working tree. Resolve `git rev-parse HEAD` once, and refuse while a path of the `require` scope
has an uncommitted change (`git status --porcelain`). Run the local gate unless it is already
green on the current ids (`gate status`; `--fresh`: always), then each push check's `command`
with `{rev}` replaced by that sha (unless its newest line on that sha, or on the same `require` content id, passed with the same
`command`; `--fresh`: always), and append one line per check: `part` its name, `kind` `push`,
`commit` the sha, `scopes` `{}` (never an id: a push line covers no scope), `content` `{<require>: <that
scope's id>}` (computed from the tree right before the check, and only while HEAD is still the sha and the
scope has no uncommitted change, else `{}`: then the line matches its sha alone), the rest as above.
The checks run in declared order, one after another, and a failing one does not stop the rest.

With `--detach`: do every check of the arguments first, then start the same command in a
background shell with its output going to a file (`<ledger dir>/<run id>.out`), note its process
id and the run id, and return. The run holds the lock until it ends. A run is finished when its
lines are in the ledger; a process that is gone with no line for a command is **abandoned**: it
recorded nothing, counts for nothing, and the gate is run again. Never read a green from anything
but a ledger line.
Each detached start first deletes the files of old runs: a run whose state is `finished` or
`refused`, or `running` with its process gone or not holding the lock (abandoned), whose newest file
is older than 7 days, always keeping the newest 3 such non-running runs of any age (what `gate
status` shows): `<ledger dir>/<id>.out`, then `<ledger dir>/detached/<id>.json`; an `<id>.out` with
no state file, older than 7 days; and a `<ledger dir>/detached/*.tmp` older than 7 days (a younger one
may be a live child's state write). Never a running run's.

**Why:** a `--tests` line is keyed on the whole `require` scope, as a whole run is, so it tested exactly the code committed; it is never in `scopes` under the scope's own name, so it can never stand in for the whole gate a push and a close need. A recorded result is what lets the next commit skip a re-run, and a run whose files
moved under it tested nothing nameable for those ids; the ids that did not move were tested
whole, so another session's write during a long run costs only the ids it touched. An unignored ledger would sit inside the ids it records,
so every row would be born stale. `--readers`: a change outside a scope cannot change what its
other tests read, so only the tests that read it need to run again. A part records every id, so
a part keyed on every file still counts toward the code scope; and a long gate wants every
part's verdict from one pass. A push check is keyed on the commit it tested and on that commit's `require` content id,
never on the tree's ids and never in `scopes`, because it tests the commit (a fresh clone, CI's platform): a tree id it
never saw would read green for code it did not run. A later commit with the same `require` id changed only what the scope
leaves out (records, prose), which the local gate's readers and lint test, so the check ran on exactly that code and is
not re-run. In a gate with no readers a records-only push therefore runs neither the local tests nor the
Linux check: lint and the CI verdict still owed cover the records, and adding readers closes that. A detached run lets the caller's job end at "started" instead
of idling, and its result is only a ledger line, so a killed run can never read green. The state files are ignored and only grow, and a finished run's result is its ledger line, so its files hold nothing the ledger lacks. A gate run is out of the MCP's scope (FRAMEWORK §8.0.2). One run per working tree: two runs at
once share the CPU and a concurrent run's file writes move the ids (INCONSISTENT rows); a git
worktree is its own tree (G-V3).
