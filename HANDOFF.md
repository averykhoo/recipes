# Orientation note

LIVING. What is true now, the next session's first steps, and facts not derivable from the code
(FRAMEWORK §5.1). The board is `context-engine task list`; this note keeps no copy of it.

The banner is written at the first clean close by `context-engine session close ...
--banner-file <banner.md> --seen none`, which puts a `## Banner (<session key>)` section before
this note's first section. Do not write that heading by hand. It holds durable lines only (the
repo's purpose, owner rules, lessons); `context-engine orient` generates the board, the asks,
the open sessions, the push state and the last close's digest, so the banner never copies them
(FRAMEWORK §5.1), and a close rewrites it only when a durable line changes.

## Banner (2026-12-21a)

- This is a public repo: no real person is named or identifiable in any file, file name or
  commit message; people appear only as group aliases (DEC-1, charter § Mandates).
- Engine pinned to averykhoo/context-engine@4ebb335ea9df67120d819a0cea58724bad8f63a6, in
  `.context-engine/env/` (a venv; rebuild per kit README § 1). The repo's own Python is the
  `recipes` conda env.
- Recipe and menu markdown is outside the gate's code scope: a content-only change needs
  `context-engine lint`, not pytest.
- Every push to master gets the CI and live-site check loop in CLAUDE.md.

## Next session

- Bootstrap (FRAMEWORK §6.9): the owner gives the charter, the first stories and any mandates.
