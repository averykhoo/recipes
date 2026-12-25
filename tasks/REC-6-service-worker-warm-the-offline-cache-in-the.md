---
type: Task
id: REC-6
title: 'Service worker: warm the offline cache in the background without blocking page loads'
brief: activate must not await warmPages; a page the user opens is fetched at once, ahead of the warm
pri: NEXT
state: closed
deps: []
source: session 2026-12-25a
created: 2026-12-25
moved: 2026-12-25a
updated: 2026-12-25a
status: deprecated
closed: 2026-12-25a
---

Service worker: warm the offline cache in the background without blocking page loads.

## Traps

- none yet

## Read first

- none yet

## Log

- 2026-12-25a (claude-code/opus-5.6): closed: Offline warm runs outside activate; an opened page is fetched first; a tap survives the new-build reload
  residual risk: none
