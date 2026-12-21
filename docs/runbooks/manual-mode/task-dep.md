LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine task dep

Add (every one must exist and must not be the item itself) or remove ids in `deps`. Keep the
existing order and add new ones at the end. On an item in NOW or NEXT (an epic excepted), an id
to add that sits below NEXT is refused, as in § task promote. `task new` into NOW or NEXT is
refused the same way for its deps.

**Why:** deps decide what an answered question or a closed task unblocks (`ask answer` reports
it), so a dangling or self dep would mislead.
