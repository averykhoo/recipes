---
type: Question
id: ASK-1
title: Rewrite git history to remove the private name from old menu commits?
pri: NEXT
state: closed
deps: []
source: session 2026-12-21a
created: 2026-12-21
moved: 2026-12-21a
updated: 2026-12-25a
last_asked: 2026-12-25a
status: deprecated
closed: 2026-12-25a
answered: {on: 2026-12-25, session: 2026-12-25a, decision: DEC-2}
---

## Context

DEC-1 rules out naming real people anywhere in this public repo. A name scan (2026-12-21) found one
private person's first name or handle in three menu lines: `menus/2026-09-19-dinner.md` line 9 and
`menus/2026-12-25-dinner.md` lines 16-17. REC-1 removes it from the current tree, but it also sits
in git history, in commits 0b25853 and 7af2978 and every later commit of those two files. That
history is public on GitHub. Removing it from history means rewriting master and force-pushing,
which changes every commit hash from the first affected commit onward.

## Options

- **Rewrite history** (`git filter-repo` replacing the name in `menus/` across all commits, then a
  force-push to master). The name is gone from the branch. Forks, clones and GitHub's cached views
  can still hold it until GitHub support purges them. Every open session's commits must be rebased.
- **Leave history as is** and fix only the current tree (REC-1). The name stays reachable in old
  commits, but from then on nothing new carries it.

## Recommendation

Leave history as is, unless the person named would mind being findable. It is a first name or
handle with no surname, attached to dishes they brought. A rewrite is irreversible, touches every
commit hash, and still leaves copies in forks and caches. Only the owner knows how sensitive the
name is, so this is the owner's call (P8: a force-push is not cheap to undo).

## Log

- 2026-12-25a (claude-code/opus-5.6): answered by the owner: DEC-2
