LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine site build

`context-engine site build <dir>` (MCP `site_build(outdir)`), a read: it writes the records as a
static HTML site into `<dir>` and nothing in the repo (no lock, no op log line, no commit).
`<dir>` is relative to the repo root, or absolute; it must be new or empty, and outside the repo
or git-ignored in it (`git check-ignore`), or the op refuses. CI runs it on every push to `main`
and deploys `<dir>` to GitHub Pages (`.github/workflows/pages.yml`); on another host, wrap the
same op in that host's pages job. By hand, write these pages, each with a link bar to the six
listings:
1. `index.html`: the repo's name, what the site holds, links to the listings.
2. `decisions.html`: § context-engine decision index's groups and lines, each id a link to its
   page, `superseded by` ids too.
3. `stories.html`: the stories (`[guards] stories`) by `story_status` in the kind's enum order:
   id, title, actor, date.
4. `board.html`: the open items of every `[working] board` kind by tier in `pri`'s enum order,
   by prefix and number, with their `brief`; then every closed item, with its `closed` key.
5. `coverage.html`: § context-engine coverage's tables, or why it is not available here.
6. `register.html`: each `## <prefix>-n` entry of `[working] register` (`RISK-n`, or the
   prefix a register kept from before uses) with its fields, anchored `#<prefix>-n`.
7. One page per decision, story and board item at `<kind>/<id>.html`: its path, its frontmatter
   keys and values, and its body as escaped, wrapped markdown text (not rendered).

On every page, an id the site holds (a record above, or an entry id in the register) is a link to it,
and every `http(s)://` URL is a link; other ids stay text.

**Why:** a reader without the CLI (the owner on a phone, anyone on GitHub) gets the listings that
a stored index once gave, and more, without anything generated being stored: a stored copy goes
stale and couples sessions through commits. The op is the engine's, not a CI
script, so a repo on another host publishes the same site.
