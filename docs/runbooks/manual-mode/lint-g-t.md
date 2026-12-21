LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [lint.md](lint.md) first.

#### G-T: Trace and existence guards

- **G-T3**: in each file `[guards] existence` lists, skipping fenced code, blockquotes and lines
  with `*HISTORY —*`: every backticked name of a file (a path with a `/`, or a name ending in a
  text extension such as `.py` or `.md`) exists case-exact, and every `file::symbol` resolves as
  for G-D3. Spans with spaces, `*`, `<`, or a leading `.` or `/` are not names. Also, every
  `code:` link of a decision that is not `status: deprecated` names a file that exists
  case-exact from the repo root and has each dotted part of its symbol as a word, by the rule
  of § context-engine decision link. *Why:
  normative text that names a file which is gone states a rule nobody can follow, and `why()`
  answers from decision links.*
- **The correctness chain** (G-I1, G-I2, G-T1, G-T2, G-T6). Each is off while a source it needs is
  unset: `[guards] charter` (G-I1), `[guards] stories`, the kind holding the stories (G-I1, G-I2,
  G-T1, G-T6), `[working] criteria` (G-T1, G-T2, G-T6) and `[guards] tests` (G-T2). A set path
  that does not exist is red. List three things: the charter's goals (each table row whose first
  cell is a goal id, `GOAL-n`, or `G-n` in a charter that uses it; a legacy `G3` is red there, but
  reads as goal 3 in a story's `goals`; `GOAL-3`, `G-3` and `G3` are one goal, by number),
  the criteria (each table row whose first cell is an id, with its `from` and `status` cells by the
  table's header; a source column may be headed `from`, `story` or `source`), and the claims (each
  match of the `[guards] claim` pattern, by default `criterion("AC-n")` or `criterion: AC-n`, in
  every file under `[guards] tests`). No goal row, no criterion row, a table of criteria missing
  its `status` or source column, or no claim at all is red: the format changed under the pattern.
  Then: **G-I1**, every story that is not `retired` names at least one goal and only goals of the
  charter, and every goal is named by one such story; no goal id leads two rows; where the
  charter has frontmatter, its `charter_status` is `confirmed` or `unconfirmed` and its
  `status`, if any, is `draft`, `stable` or `deprecated` (an `unconfirmed` charter is not red,
  but tell the owner it awaits their review, as orient does). **G-I2**, every
  story that is not `retired` has an `actor` of `owner`, `human:<id>` or `agent (reconstructed
  from ...)`, a `date` of YYYY-MM-DD, a `story_status` of live, unspecified or unconfirmed, and
  `unconfirmed` goes with an agent's actor only; every story with an agent's actor that is `live`
  or `unspecified` has a `confirm` line in the op log (§ context-engine record confirm), and no
  story such a line confirmed is `unconfirmed` again; every `retired` story has a `retire` line in
  the op log (§ context-engine record retire), and every story such a line retired is still
  `retired` with `status: deprecated`; only a `retired` story has `status: deprecated`; every id
  in a story's `superseded_by` or `supersedes` is a story, and only a retired story has
  `superseded_by`. Not read: a retired story's frontmatter after its retirement, its amendments, and
  whether `supersedes` mirrors `superseded_by`; the op log is trusted as written. **G-T1**, every
  `live` story's id is in the `from` cell of a criterion that is not `retired`, and every
  `unspecified` story's id is a whole word in an open board item. **G-T2**, every `tested` or
  `manual` criterion is claimed, every claimed id is a criterion, and every status is planned, tested, manual, deviates or retired. **G-T6**, every
  `from` cell names at least one id, each a story or decision that exists (a criterion's actor is
  its source's). *Why: the chain from goal to test is what makes correctness checkable; a link that
  points at nothing looks traced and is not, and a criterion marked tested whose test was deleted
  keeps reading as tested.*
