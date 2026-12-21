LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

## Criteria

Criteria are rows of the `[working] criteria` file (FRAMEWORK §3.3), not records: lint reads them
in place (G-T1, G-T2, G-T6). Both operations write one row and leave every other byte of the file
as it was. Never reflow, re-pad or re-sort the table: a hand-edited table stays as its editor left
it. Neither is a milestone: the next commit carries the file and the op line.
