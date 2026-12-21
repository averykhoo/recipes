LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine commit

`context-engine commit [<paths> ...] -m "<title>" [-m "<paragraph>" ...] [--sweep] [--co-author
"<name> <email>" | --model <model-id>]` (or `-F <file>`; over MCP `commit(paths, message, sweep,
co_author, model)`). With paths it takes the uncommitted op lines
naming a path it carries, any session's or lane's, and the paths those lines name in turn; with none, your session's
uncommitted op lines of your lane (`CE_AGENT`) (§ What every write does, **Commit the write**). Your session's other
lines stay uncommitted, and the reply names them: ``left uncommitted: <n> op lines of this session that name no path
given; `context-engine commit -m` with no paths, a milestone or the close takes them``; another session's lines it
left are named `left uncommitted: <n> op lines of <key>` (`<key> lane <lane>` for a subagent's). `--sweep` takes every line, whoever wrote it:
use it once the owner, or housekeeping's stale-stub step, says that session is dead. **Run the gate first** when the commit carries code or tests (one of only records and prose needs lint and the readers, never the test command): it runs none. When `[gate] require` names
a scope, it refuses a path in that scope (a directory: any file under it) unless a green whole-gate run
covers the scope's id, or (no parts) the newest `--tests` line on that id passed with the command now and names each changed
test file the commit carries (§ context-engine gate run, gate status); the paths the op log's lines name are not
counted. By hand: check that first, then:

1. Re-read `git status` and `git log -3`: another session may have committed since.
2. Take the uncommitted op lines naming a path you carry, whoever's, and the paths they name in turn, until
   no new path appears (with no paths, your session's lines of your lane; with `--sweep`, every line), as § What every write does, **Commit the write**, says.
3. `git add -- <each named file git has never seen>` that you take, and every new file under a
   directory you name (with lines left behind, add them to the temporary index of step 5 instead). Do not name a path git ignores (the engine refuses one; `git add
   -f` it first if it belongs in git), the whole repo (`.`), a path outside the root, or
   pathspec magic (`:/`). A record the op lines name must parse (as § What every write does
   says).
4. The message is your text, then the engine's lines, then your closing trailer paragraphs: `Ops:
   <op> <id>, ...` naming the op lines the commit carries, and the `Also carries ...` paragraph
   when another session's lines go in. Then `Session: <key>` and the `Co-Authored-By:` line (below), added to your last paragraph when
   that is a closing trailer paragraph (every line `Token: value`, or indented to continue the
   one before, and one of them `Session:`, `Closes:` or a `<who>-by:` such as `Signed-off-by:`),
   else as a paragraph of its own, so a last paragraph of `Sabotage:` lines stays body: git reads
   trailers only from the last paragraph. A closing paragraph that has the `Session:` trailer
   already keeps it, as it keeps a `Co-Authored-By:` naming the same address, and one naming
   another session is refused.
5. With no line left behind: `git commit --only -F <message file> -- <your paths>
   docs/ledger/ops.jsonl <the paths the lines name>`; if it fails, `git rm -q --cached` what step 3
   added. With lines left behind, never `--only` on the op log (it would carry their lines
   without their files): use the temporary-index steps of § What every write does, **Commit the
   write**, and write the op log blob's file from Git Bash (PowerShell's `>` writes UTF-16).

Before committing it runs lint and refuses when a failure sits on a path the commit would
carry (a given path, a file under a given directory, the op log, a path a taken op line names),
naming the failure and its remedy; a failure on any other path is not this commit's, and the
gate still reports it. By hand: run `context-engine lint` and check no failure names one of your
paths.

It writes no op line: it changes no record. It commits whatever `[engine] commit` says, and
refuses (exit 2) whenever it commits nothing, naming why (among them: nothing changed among
the paths given). Its reply counts the files git committed.

**Multi-line text goes through a file.** A commit message, owner words or a record body is written to a file
(`commit -F`, `--file`, `--body-file`, or the harness's file-write tool) and read from it, never passed as a shell
here-string: pick the shell first, then write for that shell. A PowerShell `@'...'@` typed in Bash is no
here-string there, and the commit's whole message came out as `@`.

**Every agent commit's message ends the same way,** through the engine or by hand (a builder in
a worktree, a plain `git commit -o`): one last paragraph holding every trailer, `Session: <key>`
with the others the harness or the task adds (`Co-Authored-By:`; `Closes: <id>` only where
FRAMEWORK §6.10 item 1 puts it), one per line, with no blank line among them and nothing after
them. Git reads trailers only from a message's last paragraph, so a `Session:` line followed by
a blank line and another trailer is no trailer to git, and § Reconciling foreign commits
(procedures.md) reads the commit as foreign. The template, whose `Sabotage:` lines
([sabotage.md](../sabotage.md) step 5) are a body paragraph of their own:

<!-- commit-message-template -->
```text
<id>: <what changed>

<why, and what the commit carries, in as many paragraphs as it needs>

Sabotage: <what was broken> -> <test> red

Closes: <id>
Session: <key>
Co-Authored-By: <name> <email>
```

Through `context-engine commit`, leave `Session:` and `Co-Authored-By:` out: the engine adds
both to that paragraph, and so does every commit it makes of its own writes. A work commit has
no `Closes:`, so its message ends in the `Sabotage:` lines; the engine reads a last paragraph
with no `Session:`, `Closes:` or `<who>-by:` trailer (`Co-Authored-By:`, `Signed-off-by:`) as
body, and puts its two lines in a paragraph of their own after it, so the `Sabotage:` lines
stay body. The
`Co-Authored-By:` value is, first hit wins: `--co-author "<name> <email>"` (`none` for no line);
the name `--model <model-id>` reads; `CE_CO_AUTHOR` in the environment (`<name> <email>` or
`none`); else the actor's model: `CE_ACTOR=claude-code/claude-opus-5-5` gives `Claude Opus 5.5
<noreply@anthropic.com>`, and a `claude...` harness whose model it cannot read gives `Claude
<noreply@anthropic.com>`. An actor with no `/` (`human:<id>`, `process:<id>`) gets none, so a
person's commit never says an agent co-wrote it. A `Co-Authored-By:` line you leave in the
message's last paragraph stands, and one for the same address is not added twice. By hand, write
the line yourself, as the template does.

**Why:** a milestone policy leaves board writes uncommitted in the tree, so a plain
`git commit -o` of a record would commit it without its op line, and G-W7 fails that commit on a
clean checkout. Committing through the engine takes the lines and the files they name together,
under the lock, so a session's own commit never splits them (FRAMEWORK §5.5 rule 4). It runs no
gate, as `git commit` runs none: the gate is the session's step before it, so a gate is never
skipped silently by a tool that was thought to run it.
