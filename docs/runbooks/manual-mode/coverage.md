LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine coverage

Read the files G-D12 reads (`[guards] coverage_spec` and `coverage_maps`; § lint): with
neither set, or G-D12 red on its config, its spec's extraction or its maps, there is no status
to give, so stop and say why. Otherwise list each component of the spec's §2 table, each §5.6
and §6.n procedure heading, each G-id it names, and each operation §8.0.2 names (§ lint, G-D12),
by class, G-ids in order of their letter and number, operations by name. Give each one the first
status that holds:

1. **built**: a G-id `context-engine lint` reports (§ lint lists every one, G-D6 among them,
   which checks nothing in the engine), or one an operation enforces at write time (G-W8,
   `session close`'s refusal; G-W10, `hk run`'s count), or an operation the engine registers
   (its name with the dot as an underscore is an MCP tool, `hk_run`), or one whose row in the
   newest coverage map has a class marked `(built)` (`EXISTING CE-n (built)`), whatever open
   board item names it: an open item naming a built element is a refinement, listed beside it
   and not counted (the map's word, as DEFERRED is);
2. **deferred**: the newest coverage map's row for it has the class DEFERRED, whatever open
   board item names it (a mention cannot tell work from an aside); note the row's reason, which
   says what un-defers it;
3. **prose-only**: that row has the class PROSE-ONLY; note the row's home, where the rule lives;
4. **open work**: the board item the row's class names (`EXISTING <id>`, `NEW <id>`) is open, or
   an open board item names it as G-D12 reads a mention;
5. **done**: the items so found are all closed;
6. **map only**: it has a row but no board item, open or closed, is so found; note the row's class;
7. **unowned**: nothing at all (G-D12 is red for it).

Beside each, name the row's board item with its state and up to five open items naming it (or,
with neither, up to five closed ones), and head the list with the totals per status, then one line, "Not yet built, deferred or
prose-only (n):", naming every item whose status is open work, map only or unowned.

**Why:** the spec carries no build marks, since an adopting repo's build is not the spec's, so
the status is generated from what G-D12 already reads instead of written by hand. It is read on
demand, never stored: a stored table would go stale with every board close, and a closed item
or a deferred row is the board's and the map's word, not proof the code exists.
