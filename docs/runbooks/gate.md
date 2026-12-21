---
type: Runbook
title: "Gate: running it so its result can be trusted, and the test baselines"
source: FRAMEWORK §7.5, §6.3, §6.8, P5, P15
created: 2026-10-13
mode: replaced
liveness: LIVING
---

# Gate

The gate is the one command whose result says the tree may be committed or pushed. What it is
and when it runs are the framework contract's § Gate; where it sits in each procedure is
[procedures.md](procedures.md); this file is how to run it so its result is true. The repo's
values (test command, interpreter, CI workflow, suites) are in its `CLAUDE.md` § Gate, never here.
A red CI run is a red gate; without CI, run CI's job by hand
([procedures.md § Push and CI](procedures.md#push-and-ci-68)).

## Running it

| Do | Why |
|---|---|
| Capture the exit code itself: `<gate> > <log> 2>&1; rc=$?`, then branch on `rc` and read the result line | piped through `tail` or `tee`, a command reports the pipe's status: a red gate reads as exit 0, and a following `&&` runs on |
| Re-measure every time; never work a count out from a recorded one | a carried-forward number stops being true without anyone noticing (P5) |
| In a second worktree, make the gate import that worktree's code, not the main checkout's (a Python editable install points at the main tree; with a `src/` layout, set `PYTHONPATH=<worktree>/src`) | otherwise the gate tests the main tree's code and passes for the worktree |
| Check a worktree out with the line endings the repo's byte checks expect (git: `-c core.autocrlf=false` on every command that checks files out) | a checkout that converts line endings fails byte-equality checks for no real reason, or hides a real difference |
| Give CI's checkout the repo's full history (`fetch-depth: 0` on `actions/checkout`; a clone with no `--depth` elsewhere) | lint reads git history: in a shallow clone G-W9 trusts a cited commit it lacks and G-W11 skips, so CI passes what a full clone fails |
| Where CI runs on another platform, declare CI's job for it as a push check (`[gate.push.<name>]`, a command that takes `{rev}`): a container set up like CI's runner (OS release, git and its config, Python), on a fresh clone of the commit | a gate green on one platform can be red on another, and the push is where it shows |
| Cadence: a scoped quick check per commit (the tests the change touches, or `gate run --tests`), the whole gate per batch and before every push | a commit needs a fast, true answer for its own change; the whole run is what proves the batch and the push |
| Every green from a clean checkout or CI reports its skip count and why (`pytest -rs`, or the runner's equivalent), and says which tests it skipped, such as ones that need local data | a skipped test ran nothing: a green with 180 skips proves less than the same green with none, and only the count shows which |
| Before a push, run the tests that need local data in the main tree, as a step of their own, and record their result beside the gate's | a clean checkout and CI lack that data, so they never run those tests, and a push is the last place left to catch what they would |
| Red: say what is red and leave it. Never commit on a red gate to make progress look verified | a commit on red is a false resume point for the next session |
| A failure you did not cause is reported, not silently fixed or buried under yours | the next reader must be able to tell whose failure it is ([procedures.md § Clean close](procedures.md#clean-close-63), item 1) |
| Record the result verbatim in the close's `guards:` receipt ([procedures.md § Clean close](procedures.md#clean-close-63), item 2), opening it with its tier (`whole`, `targeted`, `red`, `partial`, `not run`), which `session close` checks against the run ledger, and naming the commit it ran on where you can; the engine appends the last whole-green id | "tests passed" is worth recording only with what it passed on, and with which run (P15) |

## The scoped gate (FRAMEWORK §8.5 G-V1)

Where `[gate]` in `context.toml` names the test command and its scopes, each run is recorded
against each scope's content id, so the code gate runs only when the code changed. By hand:
[manual-mode.md § The scoped gate](manual-mode/about-gate.md).

| Do | Why |
|---|---|
| Run the gate as `context-engine gate run`, not the bare command | only a recorded run lets the next commit skip a re-run |
| Before a commit, `context-engine gate status --require <scope>`, and run what it names; a task's commit may instead take `context-engine gate run --tests <its tests>` (those and the readers, recorded); the whole gate at a batch's end, before a push, or when the change outgrows its tests; the close says which ran (`targeted` after a `--tests` run), and past `[working] whole_gate_every` code closes with no `whole` close, every close and orient nag until one | a green run on the scope's current id already covers the code; a `--tests` run lets `commit` pass when it names each changed test file, but never turns `--require <scope>` or the push green |
| After a hand edit to a file the scope leaves out, `context-engine gate status --require <scope>+readers`, and `context-engine gate run --readers` if it is red | the readers read files the scope leaves out and re-run on every file; the commit refusal skips them: their id moves on every engine write, any session's |
| Exclude only what no test reads but the readers, and keep a guard that fails any other test that opens an excluded path (with parts, of the part's own scope: `gate run` names the running part in `CE_GATE_PART`) | an exclusion fails open: an excluded file never makes a green run stale |
| Review by hand what the guard cannot see: a test that only checks an excluded path exists (`stat`, `exists`), and a read at collection time (module level, a `parametrize` argument) | neither raises the event the guard watches |
| Run the guard where the tests run: its module must be importable in the repo's test environment without installing the engine there (put the engine's `src` on `PYTHONPATH`), and `[gate] command` names that environment's interpreter (`{python}` only if that is the engine's own) | the engine is never installed into a target's environment, and `{python}` is the engine's interpreter |
| A run whose files changed while it ran records only the ids that did not move; when every id moved (`INCONSISTENT`) it counts for nothing: run it again | it tested no set of those files anyone can name |
| Keep the checkout's line endings as committed: `core.autocrlf` `input` or `false`, not `true` (kit README § 2a fixes a clone already CRLF) | the id hashes bytes: CRLF where the engine wrote LF stales a green run, and an LF worktree never matches a CRLF main |
| Split a gate too long for one command into parts (`[gate.parts.<name>]`), each keyed on the scope it reads, and keep a long part off a scope that holds HANDOFF.md or the records | a part re-runs only when its own files move |
| A commit of only records and prose: `context-engine lint`, and `context-engine gate status --require <scope>+readers` after a hand edit outside the scope; the test command does not run. A test is code: lint G-V5 fails a required scope that leaves one out | records and prose do not stale a scope that excludes them, and a test edit always needs a green run |
| Key a slow part (a fuzz or property sweep) on a scope that holds only the logic it exercises | a prose or record edit never stales it |
| A gate longer than you can wait: `gate run --detach` returns `run <id>`; read it with `gate status` or `gate wait <id>` (in the background) | nobody idles on it; a killed run writes no row: run it again |
| After the close, `context-engine gate run --stale`, then `context-engine gate status --require <scope>+parts` | the commit refusal checks only that every part passed on the code; this checks that every part is fresh |
| Push when `gate status --require <scope>+push` is green; `gate run --push` makes it so: the gate unless covered, then each push check on HEAD. No push checks: a whole-gate run (parts: `+parts`) | the id covers no ignored file or environment; a push check tests the commit |

## Test baselines

One dated baseline per suite (P5): its pass count, and its time where that matters, with when it
was measured.

- **Where it lives.** For the gate's own suite, the baseline is the `guards:` receipt of the
  newest `kind: close` entry in the ledger whose receipt opens `whole:` (an older tier-less one
  counts), dated by that entry's session key; a pause or open
  entry carries none. A suite outside the gate (a slow, performance or numerical suite) keeps one
  dated line where the repo's `CLAUDE.md` § Gate names it; a new measurement replaces it
  (git keeps the old).
- **Blame.** A tiered close's receipt ends with `whole gate last green at <id> (commit <sha>,
  <when>)`, written by the engine: a red found later is bisected from there.
- **Compare every run with its baseline.** Fewer passing tests, a test that vanished, a skip that
  grew or a time that jumped is a regression.
- **An unexplained regression is a blocker.** Do not commit over it. An explained one (a test
  removed on purpose, a suite split) says why in the commit message and the close summary.
- **A numerical or performance check** moves only within its declared tolerance against a frozen
  baseline (FRAMEWORK §3.3); the tolerance is the repo's, in its criteria.
