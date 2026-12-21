LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine record new

1. Take the next free id in the kind's series (as `context-engine task new`), or `--id`, one this
   session reserved: `DEC-n` in `docs/decisions`, `STORY-n` in `docs/stories`, file `<id>-<slug>.md`.
2. Frontmatter: `type`, `id`, `title`, then the keys you were given. Any **required** key you
   were not given is filled only if its only possible value is the present: a date-typed key (`decided`,
   `date`) with today, a key-typed one (`session`) with your session key. Everything else
   required, `actor` above all, must be given; if it is missing, stop. If you were given
   `stale_after`, stop unless it is a timestamp with its offset that has not yet passed (G-D4 of
   § context-engine lint; off with it). For a story (the kind
   `[guards] stories` names), stop too unless it passes G-I2 and G-I1 of § context-engine lint:
   `actor` is `owner`, `human:<id>` or `agent (reconstructed from ...)`, `story_status` is from the
   vocabulary but not `retired`, and `unconfirmed` when the actor is an agent's (§ context-engine
   record confirm moves it on), there is no `status: deprecated`, `supersedes` or
   `superseded_by` (§ context-engine record retire writes those), and `goals` names at least one
   goal of the charter, each spelled as the charter spells it (`GOAL-n`, or `G-n`). A record carried over from a repo's own log (an entry
   added after its import) gets `aliases: [<old id>]` here, under G-D2's alias rule; a decision's
   aliases are fixed from then on (`decision set` refuses them). For a decision, stop unless it
   passes G-I3 of § context-engine lint: a ruling made on the owner's delegation (the owner said
   "you decide", and an agent or another human made the call) has `ruled_by: <who ruled>` (never
   `owner`, in any case) and an `actor` that is not the owner alone (`owner asked`), and its body
   is the owner's delegating words verbatim, then a `## Ruling` heading with the ruling under it;
   any other decision has no `## Ruling` heading (both checks off while `[guards] off` names
   G-I3). Stop too, whatever `[guards] off` names, if a decision was given a `status` key,
   `decision_status: SUPERSEDED`, `supersedes` or `superseded_by`: only § context-engine
   decision supersede writes those, with both links (G-W4 and G-D3 check them at rest, but this
   stop is not behind their off switches). A
   decision's `decision_status`, when you were not given one, is the status it is born with:
   `ACCEPTED` if it is the owner's own (`actor` is `owner` or `human:<id>`, in any case, and it has
   no `ruled_by`), else `PROVISIONAL` (an agent's call, or a ruling on the owner's delegation); a
   decision kind whose enum lacks `ACCEPTED` (a `context.toml` from before it) gives the owner's
   own `PROVISIONAL` too. Stop if the owner's own is given `PROVISIONAL` (that means a call
   awaiting review, and the owner's word awaits nothing) while the enum has `ACCEPTED`, or if an
   agent's call is given `ACCEPTED` (only § context-engine decision accept marks a call reviewed,
   and logs it) or `BUILT` (only `decision accept <id> --built` does, once its task is closed; an imported one,
   with `imported_from`, is exempt); `BUILT`, `DEFERRED` and `REJECTED` are taken as given on the owner's own
   decision, `DEFERRED` and `REJECTED` on an agent's call too. For every
   kind, whatever `[guards] off` names, stop if the text holds a `## Amendments` line: the text
   below it would fall outside `body_sha` and read as a later amendment (a later note goes in with
   § context-engine record amend, once the record exists). Stop too, unless `[guards] off` names
   G-D3, if the text, outside inline code, fenced code, blockquotes and `*HISTORY —*` lines,
   cites an id of a configured series that no record or alias has (other than the id being
   written, or one this session reserved: § context-engine id reserve), or a `<id> § <section>`
   whose target has no such section (as § lint's G-D3 reads one): lint G-D3 would fail the stamped text for good. An id of
   another repo goes in backticks, with the repo named in the words around it; in an owner's
   quote that is markup, not a change of their words (or quote the words as a blockquote).
3. Body: the text, verbatim (owner words keep their line breaks), one final newline.
4. Stamp it at once (`context-engine record stamp`): `body_sha` is the last frontmatter key.

**Why:** owner intent is recorded verbatim, now (§6.2), and a record stamped when it is created can
never be quietly rewritten. Who decided is never guessed: an `actor: owner` on the agent's own call is
the worst error this file can hold, and a call the owner delegated is still the agent's (`ruled_by`).
