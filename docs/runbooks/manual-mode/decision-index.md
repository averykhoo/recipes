LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision index

A read (MCP `decision_index`): every decision, from its frontmatter alone, never its prose. Write
nothing; print:
1. `# Decisions`, a blank line, then the line
   ``Printed on demand from each decision's frontmatter by `context-engine decision index`; never stored.``
2. For each `decision_status` in the kind's enum order (then any other value, alphabetically)
   that has decisions: a blank line, `## <status>`.
3. Under it, group by each decision's first tag (`untagged` if none): tags alphabetical,
   `untagged` last. Per group: a blank line, `### <tag>`, a blank line, then one line per
   decision by id number:
   `- [<id>](<the record's path from the repo root>): <description, else title> *(<actor>, ruled by <ruled_by> where set, <decided>)*`,
   followed by `; superseded by <ids, comma-separated>` when `superseded_by` is set (the id its file name
   leads with; an old list of ids is read as it stands).

**Why:** the listing is what a stored `index.md` used to hold, and printing it on demand means it
can never be stale and no two sessions collide on it. OKF v0.3 §8 lets a consumer synthesize an
index on the fly, and the published site (§ context-engine site build) carries it for a reader
without the CLI (FRAMEWORK §6.5). A repo that still sets `[working] decision_index` loads as
before; orient names the key and the stored file to remove.
