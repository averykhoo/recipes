LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision find

A read. List the decisions matching every filter given: `--status` (case-insensitive),
`--tag`, `--links-to <target>` (as § context-engine why matches it) and `--text` (in the id,
title, description or body, case-insensitive). One line each by id:
`<id> <status> <title> (<actor>, <decided>)  [<tags>]`.

**Why:** "what did we decide about X" is answered by one-line rows, not by opening every file.
