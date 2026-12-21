---
type: Runbook
title: "Manual mode: every engine operation done by hand, and why each step exists"
source: FRAMEWORK P16, §7.5
created: 2026-10-08
mode: generated
liveness: LIVING
---

# Manual mode

Every operation the engine (`context-engine`, `python -m context_engine`) performs, written as steps a person
or an agent can follow with a text editor, git and a SHA-256 tool. It exists for two reasons
(FRAMEWORK P16):

1. **Fallback.** A repo with no Python can still run the framework: slowly, by hand, with the
   same files and the same rules.
2. **Reference behaviour.** Each step says **why** it exists. When the engine errors, refuses
   oddly or writes something that looks wrong, this is the statement of what the right result
   was, so the agent can finish the job by hand *and* fix the engine.

This file is generated. Each operation's text is its own file in [manual-mode/](README.md)
(`<group>-<op>.md`, or `<op>.md` for one without a group), and [common.md](common.md) holds what
every write needs. To do one operation by hand, read common.md and that operation's file, not this
one; the order a procedure runs them in is the companion runbook, [procedures.md](../procedures.md).
Edit those files, never this one: in the engine repo the gate fails if this file is not their
stitch, if a `context-engine` subcommand has no file, or if a file has no **Why**.

- [What every write does](common.md)

- [Committing a write](write-commit.md)

- [The op log line](write-oplog.md)

- [Record kinds](record-kinds.md)

- [The two hashes](hashes.md)

- [When the MCP tools are missing](mcp-missing.md)

---

## Sessions

- [context-engine session start](session-start.md)

- [context-engine session close](session-close.md)

- [context-engine session pause](session-pause.md)

- [context-engine session abandon](session-abandon.md)

- [context-engine session touch](session-touch.md)

- [context-engine session tasks](session-tasks.md)

## Reading

- [context-engine orient](orient.md)

- [context-engine routes](routes.md)

- [context-engine coverage](coverage.md)

- [context-engine site build](site-build.md)

- [context-engine lint](lint.md)

- [G-D: Doc guards](lint-g-d.md)

- [G-W: Working-state guards](lint-g-w.md)

- [G-T: Trace and existence guards](lint-g-t.md)

- [G-I: Intent guards](lint-g-i.md)

- [G-V: Verification-state guards](lint-g-v.md)

- [G-R: Route guards](lint-g-r.md)

- [context-engine plan check](plan-check.md)

## Reserved ids

- [context-engine id reserve](id-reserve.md)

## The board (tasks and owner questions)

- [context-engine task new](task-new.md)

- [context-engine task import](task-import.md)

- [context-engine task set](task-set.md)

- [context-engine task promote](task-promote.md)

- [The last rerank](last-rerank.md)

- [context-engine task dep](task-dep.md)

- [context-engine task comment](task-comment.md)

- [context-engine task touch](task-touch.md)

- [context-engine task close](task-close.md)

- [context-engine task reopen](task-reopen.md)

- [context-engine task section](task-section.md)

- [context-engine task list](task-list.md)

- [context-engine task show](task-show.md)

## Owner questions

- [context-engine ask new](ask-new.md)

- [context-engine ask raised](ask-raised.md)

- [context-engine ask later](ask-later.md)

- [context-engine ask comment](ask-comment.md)

- [context-engine ask answer](ask-answer.md)

- [context-engine ask decide](ask-decide.md)

## Batons and pauses

- [context-engine baton add](baton-add.md)

- [context-engine baton list](baton-list.md)

- [context-engine baton done](baton-done.md)

- [context-engine baton expire](baton-expire.md)

- [context-engine pause open](pause-open.md)

- [context-engine pause resume](pause-resume.md)

- [Housekeeping (FRAMEWORK §6.11)](about-hk.md)

- [context-engine hk close](hk-close.md)

- [context-engine hk stamp](hk-stamp.md)

- [context-engine hk run](hk-run.md)

- [context-engine hk comment](hk-comment.md)

## The residual-risk register

- [context-engine register show](register-show.md)

- [context-engine register retire](register-retire.md)

- [Docs: freeze and archive](about-doc.md)

- [context-engine doc freeze](doc-freeze.md)

- [context-engine doc archive](doc-archive.md)

## The banner

- [context-engine banner show](banner-show.md)

- [context-engine banner set](banner-set.md)

- [Criteria](about-criterion.md)

- [context-engine criterion new](criterion-new.md)

- [context-engine criterion set](criterion-set.md)

## Append-only records (decisions and stories)

- [context-engine record new](record-new.md)

- [context-engine record stamp](record-stamp.md)

- [context-engine record amend](record-amend.md)

- [context-engine record correct](record-correct.md)

- [context-engine record waive](record-waive.md)

- [context-engine record retire](record-retire.md)

- [context-engine record migrate](record-migrate.md)

- [context-engine record confirm](record-confirm.md)

- [Decisions](about-decision.md)

- [context-engine decision supersede](decision-supersede.md)

- [context-engine decision set](decision-set.md)

- [context-engine decision accept](decision-accept.md)

- [context-engine decision unaccept](decision-unaccept.md)

- [context-engine decision link](decision-link.md)

- [context-engine decision relink](decision-relink.md)

- [context-engine decision find](decision-find.md)

- [context-engine decision show](decision-show.md)

- [context-engine decision index](decision-index.md)

- [context-engine decision import](decision-import.md)

- [context-engine why](why.md)

## The session's own commits

- [context-engine commit](commit.md)

- [The scoped gate](about-gate.md)

- [context-engine gate run](gate-run.md)

- [context-engine gate wait](gate-wait.md)

- [context-engine gate status](gate-status.md)

## Bootstrap

- [context-engine init](init.md)
