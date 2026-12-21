LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read this file before any operation's file.

## When the engine and this runbook disagree

- **A refusal is not a bug.** Refusals are the engine doing its job: every one prints a remedy.
  Do what the remedy says. Only treat a refusal as a bug when the Why below says the write should
  have been allowed.
- **The engine is wrong** (it wrote what this runbook says it must not, or refused what it must
  allow): finish the step by hand from this runbook, then fix the engine with a test that fails
  first (break the code, watch the test go red, restore), and name the step here in the commit message.
- **This runbook is wrong** (the engine is right and the text is stale): fix the text in the same
  commit as the code it describes. The Why is the tiebreaker: whichever side serves it wins.
- **Neither is clearly right:** it is a decision. Record it as a decision, or ask the owner if it
  changes what they asked for.

## What every write does

These hold for every operation below. The per-operation sections only list what is extra.

| Rule | By hand | Why |
|---|---|---|
| **Take the lock** | No lock exists by hand. Instead: re-read the file immediately before editing it, and run `git status` and `git log -3` before committing. | Several sessions share one checkout. The engine's OS lock stops two writers losing each other's change; by hand, re-reading is the only defence. |
| **Check the caller** | Know your session key (like `2026-10-08e`) and your actor (`human:<id>`, `process:<id>`, or `<producer>/<version>` such as `claude-code/<model-id>`). An agent actor is written in its committed form: the model lowercased, from `claude-` on, split on `-`, `_`, `.`, a leading `claude` and any date (8 digits), `v1:0` or `latest` part dropped, 1-2 digit runs joined by `.`, the rest by `-` (`claude-opus-5-5` becomes `opus-5.5`); note the exact id in `.context/actors.jsonl`. Every write below records them. A subagent working one task under the coordinator's key also sets its lane, `CE_AGENT=<task id>` (the global `--agent`, MCP `agent`): every line it writes carries `"lane": "<task id>"`, so its commits take its own lines and no one else's. | Each write has to say which session made it and who did it. Without that, nobody can find a change or trace it back (OKF §7). |
| **Validate before writing** | Check the result against its kind's schema (table below). If it fails, do not save it. | A bad record that reaches disk breaks every later reader. The engine checks before writing any byte. |
| **Change only your own lines** | Edit only the frontmatter keys the operation names. Keep every other line exactly as it was: order, quoting, comments, unknown keys. Keep the file's line endings. | Byte-stable writes keep diffs reviewable and keep keys that other tools own (OKF §4.1). |
| **YAML shapes** | Lists in flow style: `deps: [PRJ-2, PRJ-3]`. Dates unquoted: `created: 2026-10-08`. Null is the bare key: `closed:`. Quote any value with `: ` in it. | Quoted dates fail the `date` type, and an unquoted colon makes the YAML mean something else or fail to parse. |
| **New keys go last** | A key the record does not have yet (`status`, `closed`, `answered`, `done`, `evidence`, `resumed`, `expired_to`, `body_sha`) is added after the last key. An existing key is replaced where it stands, keeping an end-of-line comment. | Keeps every untouched line in place, so the diff shows only the change. |
| **New records** | Frontmatter, the closing `---`, one blank line, the body, one final newline. `deps: []` is written even when empty. | One shape for every record keeps hand-written and engine-written files identical. |
| **Bump `updated`** | On every write to a board item (task or question), set `updated: <session key>`. | It is how a reader sees a record was touched this session without reading the op log. |
| **Log the operation** | Append one line to `docs/ledger/ops.jsonl` (format below). | The op log is the audit trail: who changed which keys, in which session. G-W7 reads it. |
| **Commit the write** | At a milestone, commit the op log with every path its uncommitted lines name, by path and at once; every other write stays uncommitted and goes into the next milestone, close or `commit` with no paths (a commit of paths takes only the lines naming them). The recipe is § Committing a write ([write-commit.md](write-commit.md)). | Lint reads the op log and the records together (G-W7), so a record committed without its line fails lint on a clean checkout. By path, so what another session staged or left untracked stays as it was. At milestones, because what they commit is costly to lose or must be at HEAD now, while a write left uncommitted costs little to lose: the next commit carries it, whoever makes it (FRAMEWORK §5.5 rule 4). |
| **Engine-owned keys** | Never hand-edit `type`, `id` or `body_sha` on an existing record. | Ids are never reused or renumbered (P3). `body_sha` pins an owner's words (G-D10). |

**Op log line**, one JSON object per line, UTF-8, `\n` endings:

```json
{"at": "2026-10-08T18:10:28+08:00", "session": "2026-10-08e", "actor": "claude-code/<model-id>", "op": "close", "id": "PRJ-8", "path": "tasks/PRJ-8-dogfood-adoption.md", "fields": ["state", "status", "closed", "moved", "updated", "body"], "mechanical": false}
```

### Session keys

A key is `YYYY-MM-DD` plus letters: `a` to `z`, then `aa`, `ab`, and so on. Keys sort by date,
then by letter count, then alphabetically, so `z` comes before `aa`.

**Where a § reference points.** A `§ context-engine <group> <op>` is the file `<group>-<op>.md` in this
directory (`<op>.md` for an operation with no group), and a group's opening text is its `about-<group>.md`
(`about-gate.md` for the scoped gate). `§ What every write does` is this file; `§ Committing a write` is
[write-commit.md](write-commit.md), the op log line's format is [write-oplog.md](write-oplog.md), `§ Record
kinds` is [record-kinds.md](record-kinds.md), `§ The two hashes` is [hashes.md](hashes.md), and `§ The last
rerank` is [last-rerank.md](last-rerank.md). The one-file manual-mode.md holds all of them, stitched in order.
