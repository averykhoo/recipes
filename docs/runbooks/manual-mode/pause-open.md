LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine pause open

1. Read the branch (`git rev-parse --abbrev-ref HEAD`) and every uncommitted path, untracked files
   included (`git status --porcelain=v1 --untracked-files=all`; for a rename take the new path),
   from git itself. Leave out the op log and every path its uncommitted lines name: step 3
   commits them.
2. New `PAUSE-n`: `title` (first line of what was in flight, cut at a word to fit 100 characters, ending `...`), `session`, `state: open`, `created`,
   `branch`, `uncommitted: [...]`, `resume_step`, `evidence` (or `none`), `deferred: [...]`. Body:
   `**In flight:** ...` + blank line + `**Resume step:** ...`.
3. Commit that file with the op log, at once: `git add -- <path>`, then
   `git commit --only -m "pause PAUSE-n (<key>): <first 60 characters of the title>" --trailer "Session: <key>" --trailer "Co-Authored-By: <name> <email>" -- <path> docs/ledger/ops.jsonl`,
   adding any path the op log's other uncommitted lines name (§ What every write does,
   **Commit the write**). (`--only` on a file git has never seen fails without the `add`. The
   `--trailer`s are the one trailer paragraph every agent commit ends with, FRAMEWORK §6.10, and
   `<name> <email>` is as **Commit the write** says.) The
   engine commits a pause whatever `[engine] commit` says, `"off"` included, and when it cannot
   commit one, it refuses but keeps the record; commit it by hand.

**Why:** the next session needs the exact state of the tree, which comes from git, not from
memory. Committing at once keeps another session's close from taking it into its own commit with
the other uncommitted op lines (FRAMEWORK §5.5 rule 4).
