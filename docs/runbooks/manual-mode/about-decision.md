LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

## Decisions

The decision kind is the one `[working] decision` names. Its link fields are lists, except
`superseded_by`, which OKF v0.3 defines as one path: the replacement's file name in the same
directory (`DEC-b-the-slug.md`; `[kinds.*] types` says `path`). The pairs
`supersedes` / `superseded_by`, `relaxes` / `narrowed_by` (each pair written together),
`creates`, `amends`, `retires`, `tasks`, `code` (`file` or `file::symbol`) and `refs`.
No decision write stores an index: the listing is printed on demand (§ context-engine
decision index) and published (§ context-engine site build).
