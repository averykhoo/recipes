LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine init

Give a repo the framework's files (FRAMEWORK §6.9). The kit is `src/context_engine/kit/` in the
engine repo at the pinned ref (or `context_engine/kit/` in the installed package), and its
`README.md` has the same steps.
1. If `context.toml` exists, keep it: check it loads (`context-engine lint` names what it
   refuses; stop and fix that first), and in steps 3 and 5 create only what it points at (a kind's
   `dir`, a `[working]` path, a route's `path`, the lock's directory).
2. Otherwise copy `context.toml.template` to `context.toml`, and set `[kinds.task]` `prefix` to
   the one the owner chose: 2 to 5 capitals naming the board (the kit's `TASK` is a placeholder;
   without the owner's choice, stop and ask, as the engine refuses). To change another kind's id
   prefix, edit `prefix` in its `[kinds.<name>]` table. A prefix is 2 to 5 capitals; none may be
   reserved (`EXP`, `HAZ`) or another kind's standard one (FRAMEWORK P3: `DEC`, `STORY`, `AC`,
   `ASK`, `RISK`, `GOAL`, `BATON`, `PAUSE`), no two kinds may share one, and none may collide with
   ids the repo already uses: search the files git tracks (`git ls-files`, skipping binary files
   and any over 1 MB) for each prefix as an id of its own, `<PREFIX>-n` or `<PREFIX>n`, and warn
   for each prefix found, with how often and where first.
3. Copy `HANDOFF.md`, `docs/charter.md`, `docs/criteria.md`, `docs/ledger/session-log.md` and
   every runbook under the kit's `docs/runbooks/` (`manual-mode.md`, `procedures.md`, `gate.md`,
   `sabotage.md`, `fan-out.md` and `release.md`) from the kit to the same paths, skipping any that
   exist.
4. `CLAUDE.md`: if it holds no `<!-- context-engine kit <version> begin -->` marker, append the
   kit's `bootloader.md` after a blank line (create the file with a `# <repo>: contract` title if
   it is absent), keeping the file's line endings. If it already has its own Gate (a level 1 or 2
   heading reading `Gate`, alone or followed by a parenthesis, a colon or a dash, outside code
   fences and HTML comments), append the kit block only, up to its end marker, so that gate stays
   the one gate (it should end with `&& context-engine lint`). If it holds an older version's block, or a
   block with no `@` import line (the inline block of a kit from before `bootloader.md`), leave it for the
   upgrade to replace (kit README § Upgrade); never add a second block. Copy the kit's
   `contract.md` to `docs/framework/contract.md` if absent. If `.claude/settings.local.json` is
   absent, write it with the `SessionStart` hook from the kit README § Hook (this machine's
   absolute paths) and `.claude/.gitignore` holding `settings.local.json` if that is absent too,
   unless the repo's hook comes from the Claude Code plugin (kit README § Claude Code plugin): then
   write no hook (the engine's `--skip-settings`), so orient does not run twice.
   If it exists and has no such hook, it holds the owner's grants: show the owner the entry and
   ask; with a yes, add it to `hooks.SessionStart`, keeping every other key and its order (the
   engine's `--merge-settings`); with a no, leave it (`--skip-settings`). Git must ignore the file,
   since the hook holds this machine's paths: when you write the hook and neither
   `.claude/.gitignore` nor the repo's `.gitignore` ignores it, write `.claude/.gitignore` holding
   `settings.local.json` if that is absent; on every later run that finds the hook and nothing
   ignoring it, say so.
5. For each of `docs/decisions`, `docs/stories`, `docs/working`, `docs/evidence` and `tasks`
   that does not exist, create it with an empty `.gitkeep`. Create
   `.context/.gitignore` and `.scratch/.gitignore`, each holding the line `*`, if absent. If no
   line of the repo's `.gitignore` ignores `.context-engine/` (the engine's environment, kit
   README § 1), append `# context-engine: the engine's pinned env (kit README § 1)` and
   `.context-engine/` after a blank line, keeping the file's line endings (create the file if it
   is absent). If no line of the repo's `.gitattributes` gives the op log (`oplog` in
   `context.toml`) `merge=union`, append `# context-engine: two branches' op lines merge line by
   line (FRAMEWORK §5.5 rule 4)` and `<op log> merge=union` the same way; a path with a space or a
   wildcard needs quoting there, so write that line with care, or warn and leave it.
6. Report in one line what you created, what you skipped, and a warning for each thing the
   owner must act on (the settings file's ignore line; a prefix already in use; a checkout that
   converts line endings, where `git config --get core.autocrlf` prints `true` and
   `git check-attr text eol -- context.toml` shows neither `eol: lf` nor `text: unset`, whose
   fix is the kit README § 2a; on a dry run, the
   settings question and a task prefix not yet chosen), and,
   when you wrote `context.toml` or the kit block, the next steps: fill `docs/charter.md` with the owner, replace the Gate stub's
   placeholder in `CLAUDE.md` with the repo's test command (or, with no stub, check the repo's own
   Gate ends with `&& context-engine lint`), set `[gate] command` in `context.toml` to that command
   with a code scope (kit README § 5) so the code gate runs only when the code changed, run lint,
   commit the kit's files by path, register
   the MCP server with `claude mcp add --scope local context-engine -- "<interpreter>" -m
   context_engine.mcp` and ask the owner to restart Claude Code (kit README § 1), then
   `session start`. Never overwrite an existing file, and
   never install anything into the repo's environment (the engine's own is `.context-engine/env/`,
   made before init, kit README § 1).

**Why:** a new repo should get every file the procedures expect in one step, the runbooks
included, so it can follow every procedure by hand from its own tree, and an existing repo
must not lose a byte of what it has: it maps its components onto the routes instead of moving
them (FRAMEWORK §11.4). The engine also refuses a file that appears while it runs (it creates
each one only if it is still absent) and a `CLAUDE.md` that changed since it read it; by hand,
`git status` before committing shows the same.
