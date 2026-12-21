LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine record migrate

`record migrate superseded_by [--apply]` rewrites the one key OKF v0.3 changed the shape of: a
`superseded_by` that is a list of ids (or a bare id) becomes the replacement's file name. By hand,
for each record of any kind whose `superseded_by` is such a value:
1. Refuse the whole run, and change nothing, when a value holds no id or two or more (a path names
   one replacement: decide which, by hand), when its id is no record of the same kind (an alias
   resolves), or when the target's file name does not lead with its own `id`.
2. Set `[kinds.<k>] types` in `context.toml` to `superseded_by = "path"` for each kind (else the
   rewritten value fails the schema check).
3. Replace the list with the target's file name (its path relative to the record's directory, POSIX:
   the bare file name in the same directory) in the frontmatter line, and nothing else: never touch
   the body, `body_sha` or any other key.
4. Log one `migrate` line per file, with `fields` `["superseded_by"]` (table above), and commit.
The dry run (no `--apply`) is steps 1 and 3 on paper: one line per record,
`DEC-a: superseded_by [DEC-b] -> DEC-b-the-slug.md`, and the `context.toml` edit to make; it writes
nothing. A second run finds nothing to migrate. Orient names the records still in the list shape
until framework 0.7, when G-D14 turns red on them.

**Why:** OKF v0.3 §6 defines `superseded_by` as one path, so a reader that follows it opens the
file; a list of ids is no path. The frontmatter is not covered by `body_sha`, so the rewrite leaves
the words and their stamp as they were; one op keeps it all-or-nothing and logged, where a hand edit
of an operation-owned key is not.
