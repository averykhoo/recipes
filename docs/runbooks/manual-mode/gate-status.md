LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-gate.md](about-gate.md) first.

### context-engine gate status

`context-engine gate status [--require <scope>[+readers|+parts|+push]]` (over MCP `gate_status`). By
hand: compute each id; it is covered when the newest ledger line whose `scopes` holds that id has
`status` `PASSED` and the `command` configured now. With `--require <scope>`, exit 1 unless that
scope's id is covered: what `context-engine commit` checks for a path in it. With `--require
<scope>+readers`, its `+readers` id too: what a hand edit to a file the scope leaves out needs.

With `[gate.parts]`, read only each part's own lines (`part` its name; `PASSED` or `FAILED`):
a scope is covered when, for every part, the newest such line holding the scope's id passed
with the part's `command` now. A part is fresh when it covers its own `scope`, and stale when it
is not fresh or does not cover the `require` scope. `--require <scope>+parts`: the scope
covered and every part fresh, what the close and the push need.

With `[gate.push]`, also read the push lines (`kind` `push`): a check passed on a commit when its
newest line with that `commit`, or with HEAD's `require` content id (computed from a clean `require` scope while HEAD is that
commit; a dirty scope gives none), has `status` `PASSED` and the `command` configured now.
`--require <scope>+push`: what `<scope>+readers` (with parts, `+parts`) needs, every push check
passed on `git rev-parse HEAD`, and no uncommitted change in the scope: what the push needs. When red for
the local gate, it names `gate run --push`, which runs just what is missing (the readers alone when only they moved).
Detached runs (`gate run --detach`) still going, or abandoned, are listed beside it. A `--tests` line (`kind` `tests`) whose `tested` holds the `require` scope's id is read apart from the scope's coverage: it passed (the newest such line, with the command now) and covers a *commit*, never `--require`.

**Why:** "did the gate pass on these files?" is answered from the ledger, not from memory. The
newest line decides, so a green run then a red one on the same files is red; and a run of
another command proves nothing about this one. The commit checks coverage, never freshness: a
part keyed on every file goes stale on every op-log line, any session's.
