LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine task new

1. Pick the kind: task (`<prefix>-n`, `PRJ-n` say) or question (`ASK-n`; prefer `context-engine ask new`).
2. The brief is at most 120 characters. Every named dep must exist. The tier's cap must have room
   (NOW 1, NEXT 5, counting open items of both kinds). Otherwise, demote something first
   (`task promote <id> LATER`). The body may cite no record id or `<id> § <heading>` that lint G-D3
   would fail (outside the `## Log`, a blockquote and inline code); another repo's id goes in backticks.
3. Id: the highest number in the series + 1. Count file names *and* `id:` keys, open and closed.
   Never reuse a number, and skip every id an `id.reserve` line of the op log holds. An id this
   session reserved is written with `--id` (§ context-engine id reserve). An item imported from a
   repo's own board keeps its number when it has one (`--id ASK-8` for an imported `Q8`), if no
   file and no `new` or `import` line of the op log ever had that id and no other session
   reserved it; it is written as the engine writes ids (no leading zeros).
4. File: `tasks/<id>-<slug>.md`. Slug: lowercase the title; replace each run of characters other
   than ASCII `a-z` and `0-9` (accented letters included) with `-`; strip `-` from both ends. If
   it is over 48 characters, take the first 48 and drop everything from the last `-` on, even a
   whole word. An empty slug gives `tasks/<id>.md`. The slug never changes afterwards.
5. Frontmatter, in order: `type`, `id`, `title`, `brief` (if any), `pri` (default LATER),
   `state: open`, `deps: [...]`, `goals: [GOAL-n, ...]` (for a task where `[guards] task_goals` names
   the kind: at least one goal of the charter, spelled as the charter spells it), `source: session <key>`,
   `created: <today>`, `moved: <key>`, `updated: <key>`. Body, unless you write your own:

   ```
   <title>.

   ## Traps

   - none yet

   ## Read first

   - none yet

   ## Log
   ```

**Why:** one file per item, with no renames, so every reference keeps working. The caps keep the
board a ranking, not a pile (G-W5). The brief is a constraint, not a summary (FRAMEWORK §5.2).
