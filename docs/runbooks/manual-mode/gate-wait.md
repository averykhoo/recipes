LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-gate.md](about-gate.md) first.

### context-engine gate wait

`context-engine gate wait <id> [--timeout SECONDS]` (CLI only): wait for the detached run `<id>`
(`gate run --detach` printed it) to end, and exit as it did. By hand: poll the ledger for the run's
lines (`run` = the id) and the run's process (a process listing); the run is over when its process
is gone. Exit 0 only when the lines it appended passed; a process gone with no line is abandoned
(nonzero: run the gate again). Run under the harness's background run, it costs no tokens while
it waits and re-invokes the caller once, when it ends.

**Why:** the caller's job ends at "started, run id X"; a deterministic waiter, not a model polling,
is what an agent's turn cannot afford.
