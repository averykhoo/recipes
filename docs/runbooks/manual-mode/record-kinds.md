LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### Record kinds (the kit's defaults)

| Kind | Id | Directory | Mode | Required keys | Enums and types |
|---|---|---|---|---|---|
| decision | `DEC-n` | `docs/decisions` | append-only | title, actor, decided, session, decision_status | decision_status: BUILT, ACCEPTED, PROVISIONAL, DEFERRED, SUPERSEDED, REJECTED; decided date; session key; tags, supersedes, superseded_by, relaxes, narrowed_by, creates, amends, retires, tasks, code, refs lists |
| story | `STORY-n` | `docs/stories` | append-only | title, actor, date, story_status, goals | story_status: live, unspecified, unconfirmed, retired; date date; goals, supersedes lists; superseded_by a path (the replacement's file name) |
| task | `<prefix>-n`, the prefix init was given (`PRJ-n`) | `tasks` | replaced | title, pri, state, created | pri: NOW, NEXT, LATER, SOMEDAY, HOLD; state: open, closed; created date; moved, updated, closed keys; deps, labels, review lists |
| question | `ASK-n` | `tasks` | replaced | title, pri, state, created | as task, plus blocks list, last_asked key |
| baton | `BATON-n` | `docs/working` | stamped | title, session, state, created | state: open, done, expired; session, done keys; created date |
| pause | `PAUSE-n` | `docs/working` | stamped | title, session, state, created, branch, resume_step | state: open, done, expired; session, resumed keys; created date; uncommitted, deferred lists |

The Mode column is the kind's `mode` value; `stamped` is the session-stamped mode (FRAMEWORK
§8.0.1).

The repo's own `context.toml` is the authority: its `[kinds.<name>]` tables set each kind's
prefix, directory, required keys and types, and a repo may have changed any of them. Read it
before writing a record by hand.

Every record also has `type:` (Decision, Story, Task, Question, Baton, Pause) and `id:` matching
its file name. OKF `status`, if present, is `draft`, `stable` or `deprecated`; record states use
their own keys (`state`, `decision_status`, `story_status`) because OKF reserves `status`.
