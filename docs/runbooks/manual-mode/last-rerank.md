LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### The last rerank

The charter's `Last rerank:` line (in its § Next milestone) holds the session key of the last
full re-rank (`procedures.md` § Rerank), or `never`. Step 5 of the re-rank replaces the value with
the session's key; it is the one edit to the charter that needs no owner. The line is a record of
when the re-rank ran, never a trigger. A re-rank is due (what orient says) only when NEXT holds no
task while tasks not at HOLD are open: what NOW holds does not matter, an owner question does not
count as a task, and neither does a held task. Where `[guards] charter` is set and the line has a value, orient quotes it after the
reason (`(last rerank: <value>)`). The owner can ask for a re-rank at any time.

**Why:** the full re-rank reads the whole board, so it runs once a sprint: when the five NEXT
slots are worked through, not each time NOW empties, and not each time owner direction lands.
