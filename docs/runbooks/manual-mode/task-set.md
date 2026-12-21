LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine task set

Change any key except the ones operations own. `state`, `status` and `closed` change by
`close`/`reopen`. `moved` changes by `touch`/`promote`. `pri` by `promote`. `deps` by `dep`.
`last_asked` by `ask raised`/`ask later`. `answered` by `ask answer` only, and `agent_decided` by `ask decide` only. `updated` changes on
every write. `type`, `id` and `body_sha` never change. The brief stays at most 120 characters. Values take the kind's declared
type: an empty value, `null` or `~` means null (so `brief=` clears the brief); a list is
comma-separated, with or without `[...]`; a date is `YYYY-MM-DD`; a key must look like
`2026-10-08e`. A set with no fields still bumps `updated`. `review` takes only values from
`[working] review_triggers` (`record-kind`, `guard`, `write-op`, `git-loss`, `long-lived`,
`shipped`): set it on an item above the design-review threshold (FRAMEWORK §5.2). Setting it on
an item already at NOW first checks its `## Design review` as in `task promote`. Do not remove it
from an item whose design review lists a `- residual:` line: close the item to file them, or take
the residual lines out first. `aliases` lists the item's earlier ids when it was imported from a
repo's own board (`aliases=[1h, est-activity]`), under G-D2's alias rule (§ lint). A new list
replaces the old one: name every alias that is dropped in the reply, since it no longer resolves.
Only a write that sets `aliases` checks them; a clash made elsewhere shows in lint G-D2.
`goals` on a task where `[guards] task_goals` names the kind: at least one goal of the charter,
each spelled as the charter spells it; never unset it on an open task (lint G-I1).
Stop, writing nothing, if you were given `stale_after` and it is empty, not a timestamp with
its offset (`2026-12-01T00:00:00Z`; our profile, FRAMEWORK §9.3.1: OKF v0.3 reads a bare date as midnight UTC, so a bare date is not one), or already passed by the
clock (one equal to now is taken), whatever the item's state: G-D4 of § context-engine lint
would be red on it (off with it). Unsetting it is always taken.

**Why:** the keys with an operation each carry a rule: caps, consistency of `state` and `status`,
`moved` meaning real progress. A raw edit would skip that rule.
