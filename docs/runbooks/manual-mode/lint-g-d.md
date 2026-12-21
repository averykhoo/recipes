LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [lint.md](lint.md) first.

#### G-D: Doc guards

- **G-D10**: every append-only record (decision, story) has `body_sha`; its `corrected:` lines
  each match the body; and with them undone, the body hash above matches `body_sha`. *Why:
  owner words are verbatim, so a rewrite must show up, and so must a bracket whose `corrected:`
  line was dropped.* Each `waived:` line under `## Amendments` (§ context-engine record waive) is in
  that shape, waives G-D3, holds a count the body above it has (non-overlapping occurrences of the
  text), and is logged by a `waive` op line of its session with that guard and text, one line per
  entry. Any entry failing one of these is red and waives nothing.
- **G-D11**: every `.md` in a bundle directory (`docs/decisions`, `docs/stories`, `tasks`, and
  each kind's directory), subdirectories included, parses and has frontmatter with a `type`. The exceptions are `log.md` and
  `index.md`, and an `index.md` may carry no frontmatter, except the one directly in a bundle directory, which may
  carry `okf_version`, `title`, `description`, `license` (OKF §8.1) and `x-` keys. **G-D14** also reads that file: its
  `okf_version`, if declared, is the quoted string the engine pins (`"0.3"`); a missing `index.md` is fine. *Why: a typeless
  file is invisible to every tool; a version a bundle declares that the engine does not follow is read wrongly.*
- **G-D0**: the contract (`contract` in `[engine]` of `context.toml`, `CLAUDE.md` by default)
  exists; it has at least one line starting `framework:`; every such line's value is
  `major.minor` or `major.minor.*` (no patch, no `-draft`; words after the value are a comment);
  and that major.minor, and the version in any `<!-- context-engine kit X.Y begin -->` marker,
  equal the first two numbers of the installed engine's version (`<engine-python> -m pip show
  context-engine`, or `context_engine.__version__`). *Why: the pin says which engine the repo's
  rules were written for; a stale one means the rules and the tool disagree.* When the contract
  holds a kit block of that version: the text between its markers is exactly the engine's
  `kit/bootloader.md` block (not the inline block of a kit from before `kit/bootloader.md`, not a hand
  edit, and with its end marker), and every `@<path>` line in it names a file, resolved against
  the contract's own directory, that exists and equals the engine's `kit/contract.md` once line
  endings are ignored (`git diff --no-index --ignore-cr-at-eol`). *Why: Claude Code loads the
  framework's rules through that import, and the framework owns the file; a missing or edited
  copy means a session runs on rules nobody shipped.* With that kit block, and a decision kind
  (`[working] decision`) whose `decision_status` enum lists values, the enum holds `ACCEPTED`.
  *Why: `init` never edits an existing `context.toml`, so an upgraded repo keeps the old enum, and
  its owner decisions are born PROVISIONAL against its contract.*
- **G-D1**: for each `[[routes]]` entry with `max_lines`, `max_bytes` or `max_width`, the routed
  file (or each `.md` under a routed directory) has at most that many lines and bytes, and no
  line wider than that many characters except table rows (lines starting `|`). *Why: a place
  with no cap bloats (FRAMEWORK P6); once the cap is reached, the way out is due: move the text,
  never just cut it (a rule to the contract or a runbook, a ruling to a decision, owed work to a
  task, what has gone stale to the archive, the ledger or an evidence doc), and delete it only
  once it has landed there, or rules are lost in the trimming.*
  With `--headroom`, `lint` also lists each such file at or over 95% of `max_lines` or
  `max_bytes`, with the same remedy, as a warning that fails nothing; none while `[guards] off`
  names G-D1.
- **G-D2**: in each kind's directories no two files carry the same id, by file name or by `id:`;
  and no id appears in two `new` or `import` lines of the op log. Every alias (`aliases:`, a
  record's earlier ids) is one word of printable ASCII with no quote, comma, bracket, brace, `/`
  or `::`; and, with case and leading zeros ignored, it is not the record's own id, not in the
  form of any kind's series (`<prefix>-n`) or of the criteria file's ids, not listed twice, and on
  no other record. *Why: an id is never reused (P3), and an old id must still name exactly one
  record.*
- **G-D3**: in each file `[guards] links` lists (each `.md` under a listed directory; skip a
  record with `status: deprecated`), outside fenced code: every relative link `[x](path#anchor)`
  and `[x]: path` names a file that exists with exactly that case, relative to the doc, and its
  anchor is a heading there (GitHub's slug: lower case, punctuation dropped, spaces to hyphens);
  every backticked `path::Name.attr` names a file that exists case-exact (a bare file name may be
  anywhere in the repo) whose text has each dotted part as a word. In each file `[guards] paths`
  lists, also every backticked file name or path (as G-T3 reads them, history notes skipped)
  names a file or directory that exists case-exact, from the repo root or the doc's directory
  (a bare name anywhere). A bare name not at the repo root that matches two or more files whose
  texts differ, line endings aside, is red (`git diff --no-index --ignore-cr-at-eol` tells),
  unless it is in a `paths` doc whose own directory holds that name. A file deleted but not
  staged counts as gone. In each current record (not `status: deprecated`), outside inline code,
  fenced code, blockquotes, `*HISTORY —*` lines and a task's `## Log`: every id of a configured
  series names a record or an alias of one, and every `<id> § <section>` names a section of that
  record: a `#` heading, a paragraph led at column 0 by a bold span opening with a number
  (a `§` before it allowed: `**5. Title.** ...`, `**§5 Title**`), or a top-level ordered item (`5. Title`: a list's first item, or one
  after a blank line, a heading, another item or an indented line); quoted, its text exactly
  (markup dropped, case ignored); unquoted, the section it starts with, or its number (`§ 5` for
  `5. ...`). Nothing indented, and no number or bold span inside a prose line, is a section.
  A text a valid `waived:` entry of that record names (§ context-engine record waive) is skipped
  for G-D3 on every line up to the entry's own, and on no line below it.
  *Why: a dead reference sends
  the reader to a file that is not there, and on Windows a link with the wrong case still opens,
  so the mistake goes unseen there.*
- **G-D4** (its liveness half only when `[guards]` lists `liveness` or `history` paths; its
  freshness half, the `stale_after` grep at the end, always): read the first
  `liveness_lines` lines (10 by default) of each `.md` there. It declares its liveness by a
  frontmatter `liveness:` key (quotes and a `#` comment allowed; any other value is red), or by a
  line outside fenced code that opens a block (the first line, or one after a blank line, a
  heading or the frontmatter) and starts, after spaces, a blockquote's `>` and `**`, `__`, `*` or
  `_`, with the whole word LIVING, ACTIVE-PLAN or FROZEN, or with `ARCHIVED <date>` (FROZEN). The
  topmost counts; the word mid-line or on a wrapped line declares nothing. A doc with none must
  match a glob of `liveness_given`, which gives it one; a doc that declares one must agree with
  its entry; a glob that matches no file is red. Under a `history` directory a doc is FROZEN or
  ACTIVE-PLAN, never LIVING. With `[working] board` set, an ACTIVE-PLAN doc names a board item in
  those lines, and at least one item it names there is open. A `liveness` list holding no doc is
  red. Whatever those lists hold, also grep for `stale_after` in every record (skip one with
  `status: deprecated`, or a `state` of closed, done or expired), in the criteria file's
  `stale_after` column (skip a `retired` row) and in the register's `- **stale_after:**` lines:
  each value is a timestamp with its offset (`2026-12-01T00:00:00Z`; a bare date is red), and
  none has passed (compare with `date -u +%FT%TZ`). *Why: a reader cannot tell whether a doc's
  status lines are still true unless it says whether it is kept current (its liveness), a plan
  left ACTIVE-PLAN after its item landed reads as work in progress, and an item past its
  `stale_after` is relied on after the date it said to re-check it by (FRAMEWORK §9.3).*
- **G-D5** (only when `[guards] numbers` lists paths): in each `.md` there whose liveness, read as
  for G-D4, is not FROZEN or ACTIVE-PLAN, outside fenced code and frontmatter, skipping every line
  with a `YYYY-MM-DD` anywhere on it (a date, a session key, a dated file name) and blanking every
  backticked or double-quoted span: no number (digits, or a spelled number from three to twenty)
  stands directly before a noun of `count_nouns`, in any case (an `open`, `closed` or `new` may
  stand between), unless `at most`, `at least`, `more than`, `fewer than`, `less than` or `up to`
  comes right before it (the number is then a bound, a rule's value, not a count). A number glued
  on its left to a letter, digit, `.`, `,`, `-`, `§`, `#` or `/` is part of a token (`R6`, `1.5`,
  `§6`, `G-D5`) and is not a count. A list whose docs are all FROZEN or ACTIVE-PLAN is red. *Why: a count typed in prose is
  never re-derived, so it goes stale unseen (P5); delete it and point at what counts it, and put
  a rule's value or a label (`Step 3 checks`) in backticks.*
- **G-D6**: nothing to check. The engine stores no generated index (listings are printed on
  demand, FRAMEWORK §6.5), so there is none to compare with its regeneration; the id stays one
  lint knows, so `[guards] off` may name it, and `coverage` reads it as built. *Why: the guard
  is for a repo's own indexes still built by parsing prose, checked from a cutoff id (FRAMEWORK
  §8.3), and the engine builds none.*
- **G-D12** (only when `[guards]` sets `coverage_spec` or `coverage_maps`; red if only one is
  set, if the spec is missing, or if the `coverage_maps` glob is absolute or has a `..`, matches
  no file, or matches a file with no `YYYY-MM-DD` in its name): outside fenced code in the spec,
  list (1) the bold component name in each numbered row of §2's table, (2) each `### 5.6` and
  `### 6.n` heading as `§6.n`, (3) every `G-` id (`G-D3`, not `XG-D3` or `G-D3x`), and (4)
  each backticked `noun.verb` name followed by `(` or the closing backtick inside §8.0.2 (from its
  `###` heading to the next heading of that level or higher), not one whose verb is a file
  extension (`gate.md`), nor the operations it writes bare (`list`); fewer than 20, 10, 30 or 30
  of a class is red (the engine's floors; a repo whose spec they do not fit sets `[guards] off =
  ["G-D12"]`). An operation the engine registers (its name with the dot as an underscore is an
  MCP tool) owns itself; check only the rest. Take the newest map by the date and session letters in its
  file name, ordered as session keys (`z` before `aa`). Each listed thing must be a whole cell
  in its class's column of a table in that map: under `Component` for a component (the cell
  may add ` (...)`), under `§` in a table with a `Procedure` column, or a `Ritual` column (the
  old name, kept by frozen maps), for a procedure, under `Guard` for a G-id, under `Operation`
  for an operation. Or it appears as a whole word in some board file, open or closed (`§6.1` is
  not `§6.13`, `G-D1` is not `XG-D1`; an operation as `hk.ratchet` or `hk_ratchet`).
  A component's former name, which the engine still accepts, counts as its name in both places:
  `Invariants` for the Residual-risk register, `Law / NFRs` for Non-functional requirements, so
  a map frozen before the rename still owns it. *Why: a spec that gains a procedure or guard
  nothing owns drifts unseen; the map is frozen, so the fix is a new dated map or a `task new`
  naming it, never an edit.*
- **G-D13** (only when `[guards] reader_docs` lists paths; a listed path that is missing is red):
  in each file there (each `.md` under a listed directory), outside fenced code and frontmatter,
  first blank every link destination (`](...)`), every reference definition line (`[x]: ...`) and
  every URL (`scheme://...`, `<scheme://...>`); then no id of a series the repo keeps stands
  alone (not glued to a letter, digit or `-` on either side): a kind's `prefix` in
  `context.toml`, the prefix leading the criteria rows (`[working] criteria`), the register's
  entry prefix (`[working] register`), and `GOAL-n` and `G-n` while `[guards] charter` is set.
  Inline code is read too. A guard id (`G-D1`), a section (`§8.0`) and a session key are not
  ids. *Why: the README is the page a stranger reads first; an id is a pointer they cannot
  follow, and what is built and what is next belongs on the board, so give the reader the
  words, or point at the board or the records site.*
- **G-D14**: for each key in the OKF v0.3 list the engine pins (the engine's defined-keys table: `type`, `title`,
  `description`, `status`, `runtime` strings; `resource`, `superseded_by`, `computation` paths; `tags`,
  `sources`, `verified`, `parameters` lists; `generated`, `executor`, `attester`, `usage_window`
  mappings; `stale_after` one timestamp), read `context.toml`'s `[kinds.*] types` and every record's
  frontmatter: a key typed with a config type that cannot hold its shape (a list key as `str`) is red,
  and so is a value of another shape (an absent, null, `""` or `[]` value is fine; a scalar or a bare
  mapping for a list key is fine). A list-valued `superseded_by` (a record, or `types` saying `list`)
  is not red until framework 0.7: orient names it. *Why: a key OKF defines, written in another shape,
  is misread by every other OKF consumer.*
- **G-D15**: no C0 control byte or DEL (0x00-0x08, 0x0B, 0x0C, 0x0E-0x1F, 0x7F; TAB, LF and CR are text) in a
  routed doc or a record file, read as bytes: one red per file naming the first byte's line, its place in the
  line and hex. Delete the byte or replace it with a space. In a stamped decision or story body whose hash
  matches, no operation can remove one, so lint prints a notice and stays green (orient prints it too); every
  record write refuses a new one. Files outside the routes are not read. *Why: an invisible byte left by a tool
  is found by no reader.*
- **G-D7**: in each file `[guards] signals` lists, outside fenced code: at most `warn_max` ⚠, at
  most `bold_caps_max` bold spans with a run of four capitals and no lower case (`**NEVER**`),
  and none of `retired_glyphs`. *Why: a signal stands out only while it is rare.*
- **G-D8**: the orientation note (`HANDOFF.md`; `handoff` in `[working]`) has at most one
  `## Banner (<key>)` heading, no other heading containing a session key, and no banner line that
  starts with a session key as a bullet or in bold. *Why: a note meant to be replaced, not added
  to, grows back as sessions stack updates on it; this is the stacking check.*
- **G-D9**: every line of `context.toml` that assigns a number (inline tables too) has a comment
  with `provenance: MEASURED` or `provenance: JUDGEMENT` and `wrong if` (or `wrong as above`),
  and the comment does not cite an example. *Why: a tuned value with no provenance cannot be
  re-judged, and a spec example is neither a measurement nor a judgement.*
