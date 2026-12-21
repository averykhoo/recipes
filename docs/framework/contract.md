# The framework contract

framework: 0.6

This repo runs the context-engineering framework (FRAMEWORK.md, in the engine repo at the
pinned ref) through the record engine, `context-engine`. `§` references below are FRAMEWORK
sections. This file is the framework's, imported by `CLAUDE.md`: an upgrade replaces it whole,
and `context-engine lint` (G-D0) fails when it differs from the installed engine's
`kit/contract.md`. This repo's own rules, its gate command among them, live in `CLAUDE.md`,
outside the kit markers; **where they narrow or override a rule here, `CLAUDE.md` wins**, so the
owner changes a rule there, never in this file. What is true now and what is next live in `HANDOFF.md` and on the board
(`context-engine task list`). Where each component lives is `[[routes]]` in `context.toml`
(`context-engine routes`); the record kinds and their schemas are `[kinds.*]` there too.

## Environment

- **The engine runs from its own environment and is never installed into this repo's.**
  `<engine-python>` below is that environment's interpreter. `context-engine` means
  `<engine-python> -m context_engine`, run from this repo's root, with `CE_ACTOR=<harness>/<model>`
  and `CE_SESSION=<key>` set in every command (shell state does not persist between tool calls).
- **The MCP server is optional** (FRAMEWORK §11.1: not in the minimum set until the §8.0.3 trial
  reports); the CLI carries every operation. Where it is registered, it carries the same
  operations as `mcp__context-engine__<group>_<verb>` tools, and Claude Code starts it per
  session over stdio; nothing is run by hand. Call `session_start(actor=...)` first: the server
  remembers the key and actor.
- **To register it, once per machine:** `claude mcp add --scope local context-engine --
  <engine-python> -m context_engine.mcp` (stored in `~/.claude.json` for this project, never
  committed: the path is machine-specific), then ask the owner to restart Claude Code. Until the
  restart, use the CLI (same functions, nothing lost).

## Gate

This repo's own test command, as `CLAUDE.md` § Gate names it, then `context-engine lint`, from
the repo root. Run it before every commit that touches code or tests, and before every push. A
commit of only records and prose (a task, a story, a decision, a doc) needs `context-engine lint`
and, where the scope names readers, the readers, never the test command. The engine's own
commits of its writes run no gate before them, and `context-engine commit` does not run it either,
so run the gate first where the commit carries code or tests. **The code gate runs only when the code
changed** (FRAMEWORK §8.5 G-V1): where `[gate]` in `context.toml` names the test command and a
code scope, run it as `context-engine gate run`, which records its result against the scope's
content id. Before a commit, `context-engine gate status --require <scope>` says whether
anything but `context-engine lint` is left to run; after a hand edit to a file the scope leaves
out, `--require <scope>+readers` also checks the tests that read such files (`context-engine
gate run --readers` re-runs just them). `context-engine commit` refuses a code path until the
scope is green. Every push runs the whole gate. Lint covers the record schemas, append-only bodies, bundles, the working state, the
routes and this contract; it fails on a hand edit to a stamped record or to this file, a broken
record or a dead route. How to run it so its result is true, and the test baselines:
`docs/runbooks/gate.md`. No guard is believed until it has been seen to fail (FRAMEWORK P7):
`docs/runbooks/sabotage.md`.

## Procedures

**Session start:** a `SessionStart` hook (`context-engine init` writes it to
`.claude/settings.local.json`) prints `context-engine orient` into your context at startup,
resume, `/clear` and compaction. It runs without a session key: if you already hold one (after a
resume, `/clear` or compaction), keep it, do not run `session start` again, and do not show your
own key to the owner as another session. Otherwise run `context-engine session start` (it prints
the key; use it as `CE_SESSION`), then work from that orient output, or run `context-engine
orient` if it is not in your context: **a failing hook is silent**, so when it is missing, say so
to the owner. If
orient opens with a `Contract` section, fix that first. The steps' order is
`docs/runbooks/procedures.md` § Session start: after `session start`, the start-of-session
housekeeping (procedures § Housekeeping, at session start); then show the owner the
other open sessions orient lists (or "none"), one line each, so they can say what to stop before
work starts; then do the batons and pause records it lists, before any other work; raise every
question it lists in chat, one line each, then `context-engine ask raised <ids>`; and read the
top item with `context-engine task show <id>`.

**Close eagerly.** As soon as every task the owner asked for is done, run the clean close
(procedures § Clean close) in that same turn, before the final reply. Never ask whether to close,
and never leave the session open waiting for instructions: what is left for the owner (an answer,
a check, a push) goes in the close's digest. Stay open only when the owner says so. More work
asked for after the close starts a new session, with `session start --follows <key>` when it
fixes what the closed session left.

Every other procedure (intake, clean close, pause, resume, push and CI, reconciling foreign
commits, housekeeping), in order, each step with its engine command and its by-hand step, is
`docs/runbooks/procedures.md` in this repo; every operation by hand is `docs/runbooks/manual-mode.md`.
When the engine errors or refuses something it should allow, do that step by hand from those
runbooks, then report the engine bug. A refusal with a sensible remedy is not an error: follow the
remedy.

## Rules

**Ultracode** (the `Workflow` tool, multi-agent orchestration) needs no per-request opt-in when
it keeps the session's own context and tokens down: bulky reading, auditing or verification
pushed into agents, only verdicts kept.
- What decides how work is split is its shape, not permission: a real fan-out with a reconcile
  step;
- one check goes to one agent, not a fan-out, and coupled work is not split up to go "faster".

**The coordinator:** the top-level session coordinates and does not do the work itself. It takes
this role for every request, one task or several, and by default whenever the board is worked.
- each task, even a lone one, goes to its own subagent through ultracode; that agent owns the
  task end to end, can persist (not `Explore`), and pushes the work down again, to its own
  subagents or a workflow;
- told to check something, the coordinator sends an agent; to verify, it sends another agent,
  never the one that did the work, and the work a commit, a push or a record write carries is
  verified that way first;
- every subagent persists its output to its own file as it goes, so a session that dies loses
  nothing;
- the top-level conversation stays clear: progress, blockers and delays, then the digest;
- tasks that touch the same files go to one agent or run in sequence (disjoint ownership,
  below);
- three things stay with the coordinator: it records owner words verbatim (§6.2), since only it
  holds the transcript; it makes the final call on a verifier's verdict, reading the report, not
  the files; and trivial bookkeeping (one engine op, `git status`) is done inline.

- **Who decides** (FRAMEWORK P8): a call that is cheap to undo, in time and tokens, is the
  agent's, recorded PROVISIONAL with its own actor and flagged in the close digest, not raised as
  a question. A local commit or a record write is cheap to undo; a push, a release, a published
  tag, deleting untracked files, owner words and anything outside the repo are not, and stay the
  owner's. A call the owner delegates ("you decide") is still the call of whoever made it:
  recorded with `ruled_by`, apart from the owner's words, never as `actor: owner`, and
  PROVISIONAL like any agent's call (FRAMEWORK §6.5).
- **Decision status** (FRAMEWORK §6.5): a decision in the owner's own words is born ACCEPTED,
  since it awaits nothing. An agent's call stays PROVISIONAL until the owner has reviewed it; then
  `context-engine decision accept <ids>` (ids and ranges, `D-4..9`, in one call) marks it
  ACCEPTED. Never accept by hand or with `decision set`. BUILT is for a decision a task carried
  out.
- **Do not use `fable` subagents unless the owner asks for them or they are really necessary.**
  Never fan out with fable: it wastes tokens.
- Commit by path, through `context-engine commit <paths> -m "<message>"`, which takes this
  session's op lines still uncommitted, and another session's only where they name a file the
  commit carries, with the records they name (it says which lines it left behind; a plain `git
  commit -o <paths>` only for paths no uncommitted op line names); never `git add -A`, never
  `git stash`: sessions may share the working tree.
- An agent commit's message ends in one trailer paragraph: `Session: <key>` with every other
  trailer (`Co-Authored-By:`, and `Closes:` where FRAMEWORK §6.10 puts it), no blank line among
  them and nothing after. Git reads trailers only from the last paragraph, so a `Session:` line
  anywhere else leaves the commit foreign. `context-engine commit` adds `Session:` and
  `Co-Authored-By:` there, as every engine commit does; the template is in
  `docs/runbooks/manual-mode.md` § context-engine commit.
- Push (§6.8): gate before every push; push only with permission; a push the owner asks for comes after the clean close and carries its commit; a background CI watcher for
  every push, keyed on the commit hash; the push is not done until the watcher reports; the
  watcher only watches. A release also follows `docs/runbooks/release.md`.
- How to delegate, persist, watch and build in rounds (§6.6): `docs/runbooks/fan-out.md`.
- Never hand-edit what an operation owns: `body_sha`, `type`, `id`, a board item's `state`,
  `status`, `pri`, `deps`, `moved`, `updated`; a story's or decision's text above
  `## Amendments`.
- Never reuse or renumber an id.
