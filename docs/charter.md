# Charter

LIVING. About a page, from the owner (FRAMEWORK §3.1): the goals, the anti-goals, and the mandates. It
is replaced only with the owner's confirmation. A story's `goals:` field names the goal ids
below, so give every goal one (`GOAL-1`, `GOAL-2`, ...) and never renumber them.

## Goals

| Id | Goal |
|---|---|
| GOAL-1 | Store my recipes somewhere convenient that I can search through and use when cooking, in a place and format that's easy to edit: markdown in git, built into pages. |
| GOAL-2 | Keep the menus I've cooked, so I know what I've made before, and for which group. |
| GOAL-3 | A home for other food-based projects, like the chocolate molds. |

## Anti-goals

- A record of real people. The repo and its whole git history are public, so no file, commit message
  or file name names or identifies a real person other than the owner.

## Mandates

- People appear only as group aliases, never by name, initials or any detail that would identify
  them. The key from alias to people is kept outside this repo. (Owner, 2026-12-21; recorded here.)
- Python runs in the `recipes` conda env, and every push to `master` is watched through CI and a
  live-site smoke test (recorded in `CLAUDE.md`).
