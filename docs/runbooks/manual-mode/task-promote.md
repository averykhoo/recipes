LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine task promote

Item open; `pri` a valid tier; the target tier has room, not counting the item itself. Set `pri`,
`moved: <key>`, `updated: <key>`. **To NEXT or NOW, a blocked item is refused** while an open dep
sits below NEXT (a closed dep never blocks): promote the blocker first, drop the dep (`task dep`), or
label the item `epic` when its job is to do other tasks (an epic is exempt). **Moving a blocker
below NEXT** (LATER, SOMEDAY, HOLD) is refused while a non-epic open item in NOW or NEXT waits on it:
move the dependent down first, or drop the dep. A move of an item with no such dependent is never refused. **Moving the NOW item down** can leave NOW short: check NOW as
in § task close and tell the owner.

**HOLD** (the last tier, where the task kind's `pri` enum has it) means held: parked until
something outside the board releases it. A held item is never ready: G-W5's NOW rule and the
empty-NOW warnings do not count it, a re-rank never reads or moves it (`procedures.md` § Rerank),
and orient flags a NOW or NEXT item whose dep is held. Move an item into HOLD with a
`task comment` naming what releases it, and out of it (`task promote <id> <tier>`) when that
happens or the owner says so; neither move is restricted, and HOLD has no cap. Where the enum
lacks HOLD, a promote to it is refused like any unknown tier, and the remedy says how to enable
it: add "HOLD" to `pri` in `enums` under `[kinds.<kind>]`, after SOMEDAY, as the kit's
`context.toml.template` has it. A question is never held.

**Promoting to NOW an item that carries `review:`** (it is above the threshold, FRAMEWORK §5.2):
first check its `## Design review` section by hand, and do not promote while any check fails.
Start a review from this template (the engine knows it verbatim, so a copy left unchanged is
refused):

```
affects: <who can be hurt: the building session, the next session, the owner, a person using plain git, every deployed repo>
- eliminated: <a risk the design cannot produce>
- reduced: <risk> | rung: <reduce|collective> | control: <the refusal, guard or rule, by name>
- residual: <risk> | rung: <reduce|collective|individual> | why: <why it was not eliminated> | control: <the guard or rule, by name>
F: <what will need doing to it later (an upgrade, adoption, a migration, a rollback), by whom, how often, and what makes it stale>
A: <how it stays as simple as possible: the fewest steps, one command, a by-hand path short enough to follow>
M: <which forms keep it from drifting>
E: <which standard components it reuses: one engine, one record format, one name per operation, one runbook section>
```

The checks: no template line left verbatim; an `affects:` line with text; at least one risk
line; every line starting `- ` is `- <class>: <risk>` with class `eliminated`, `reduced` or
`residual`, then ` | key: value` fields from `rung`, `why`, `control`, `affects`; a `reduced`
or `residual` line has a `rung` from `eliminate`, `reduce`, `collective`, `individual` (a
residual is never at `eliminate`; a risk controlled only at `individual` is a `residual`, P17); a `residual` line has `why` and `control`; and `F:`, `A:`,
`M:` and `E:` lines, each with text. Any other unindented line is an error.

**Why:** re-ranking is progress on the board, so it bumps `moved`, and it is where the caps are
enforced. Promotion to NOW is the last point before building starts, so it is where a design
above the threshold must show whom it can hurt and how each risk is controlled (P17, P18).
