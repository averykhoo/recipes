LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

## Housekeeping (FRAMEWORK §6.11)

One of housekeeping's operations lives with its records: `baton expire` (MCP
`hk_expire_batons`). The others are here. Each
write is mechanical (`"mechanical": true`), with actor `process:housekeep` unless the caller
gives one, and none forms new intent: each carries out what a commit or the ledger already says.
