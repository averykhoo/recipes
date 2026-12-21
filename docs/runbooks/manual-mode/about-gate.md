LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

## The scoped gate

The gate's result is recorded against a content id of each scope's files (`[gate]` in
`context.toml`; FRAMEWORK §8.5 G-V1), so a scope whose files have not changed since a green run
needs no re-run. Each id is computed the same way:

1. List the files: `git ls-files -z --cached --others --exclude-standard` from the root, each
   once, sorted by its UTF-8 bytes. Keep those a scope glob in `include` matches and none in
   `exclude` matches, as whole `/`-separated paths: `**` spans directories (`docs/**`,
   `**/*.md`), `*` and `?` stay inside one part. Skip a listed file the work tree lacks, the
   engine's lock file (`[engine] lockfile`) and everything in the run ledger's directory.
2. Hash, with SHA-256: the header `context-engine-gate/g1/<scope>/` plus the scope as
   JSON with sorted keys and sorted lists (`{"exclude": [...], "include": [...], "readers":
   [...]}`, `", "` and `": "` separators) and a NUL byte; then per file its path, NUL,
   `<size>:<sha256 hex of its bytes>`, NUL.
3. The id is `g1/<scope>:` and the first 16 hex characters.

A scope with `readers` (the tests that read files it leaves out) has a second id,
`<scope>+readers`: the same steps over every file (`include = ["**"]`, `exclude = []`, its
`readers`), named `<scope>+readers`.

*Why: content, never a commit id, so `git add` and `git commit` leave a green run green; a file
gone from the tree is skipped as it is once its deletion is committed, so that commit leaves it
green too; the scope's own definition is in the hash, so a changed glob matches no old run.*
