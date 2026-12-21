LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [lint.md](lint.md) first.

#### G-W: Working-state guards

- **G-W1**: the banner key is not older than the newest `kind: close` entry, unless that entry's
  `banner:` receipt is `kept <the banner's key>` and another close says `banner: set` or kept
  that same banner; and once a session has closed, the orientation note has a `## Banner
  (<key>)` heading. *Why: a close that neither replaced the banner nor said it kept it may have
  left the next session reading an out-of-date banner; one that says it kept it judged that no
  durable line changed, and orient generates the rest (FRAMEWORK §5.1). A banner no close has
  written since closes carry the receipt may still copy what orient generates, so it is cut
  once before any close keeps it.*
- **G-W2**: at most 2 `kind: pause` entries above the topmost close (G-W2 and G-W6 read the file
  top-down; G-W1 compares keys).
- **G-W3**: no open baton or pause from a session with 2 or more closes/pauses after it. *Why:
  work carried over from earlier sessions must be done or become a task, not drift.*
- **G-W4**: on every board item, `state: closed` if and only if `status: deprecated`; no
  open question carries `answered:` (an answered question never reopens, § task reopen); every
  open question's body states its context, two or more options and a recommendation with its
  reasoning, as § ask new says; on every decision, `decision_status: SUPERSEDED` if and only
  if `status: deprecated`; and every decision that is `ACCEPTED` and not the owner's own (its
  `actor` is not `owner` or `human:<id>`, or it has `ruled_by`) is named in the `ids` of an
  `accept` op log line (§ decision accept). *Why: the owner answers a question in one line only when it carries
  what they need to decide; the doc guards and G-I3 skip a deprecated decision as history, so a
  hand-set `status` hides one; an agent's call accepted by hand leaves no record of its review.*
- **G-W5**: NOW holds exactly 1 open item (if any not at HOLD are open: a board of held items
  only may leave NOW empty). NEXT holds at most 5.
- **G-W6**: the newest close has `rows:`, a `guards:` receipt and a `read:` receipt; its
  `guards:` text matches `[working] gate_receipt` unless that is `''`; and where it has a
  `- **tasks:**` line, its `rows:` names every id on that line. *Why: the close's refusal of
  rows that miss a named task (§ context-engine session close) does not cover a close written or
  edited by hand.*
- **G-W11**: no `kind: open` stub, any session's, is stale as § context-engine session abandon
  step 2 counts it (3 or more closes or pauses of other sessions after its last activity). In a
  shallow clone (`git rev-parse --is-shallow-repository` says `true`) report nothing: the commits
  that are a session's last activity may be cut off. *Why: a dead session must not look live;
  the remedy asks the owner first, since a live session that only reads looks the same until it
  runs § context-engine session touch.*
- **G-W12**: an open item at NOW that carries `review:` passes the design-review checks of
  `task promote`. *Why: the promotion refused it, so a failing review there was edited by hand.*
- **G-W13**: every `- residual:` line of a closed item carrying `review:` has a register entry
  with the same risk text and that task in `from:`; every register entry has `affects`, `why not
  eliminated`, `control` and `from` lines; no two entries share an id or a number. *Why: the register is
  what is handed over, so a residual missing from it is a risk nobody downstream is told about.*
- **G-W14**: a banner line names no closed board item, ask, pause or baton: an id whose prefix is a
  board, baton or pause kind and whose record has a `state` other than `open`. Decisions, stories, open
  items, ids of no record and ids of another repo's prefix pass. *Why: a banner line naming an item
  goes stale the moment the item closes, and orient generates the board.*
- **G-W7**: for each board item and each of `moved`, `updated`, `closed`, `last_asked`: the value
  equals the `session` of the newest op log line for that id whose `fields` lists the key; with
  no such line, the value is older than the log's first session. Every op log line parses as
  JSON, and a `lane`, where a line has one, is a lane id (a letter or digit, then up to 63
  letters, digits, `.`, `_` or `-`). A line carrying `as` (housekeeping's `last_asked` stamp, or a `task import` keeping a
  legacy board's history) is checked against the key `as` gives for that field instead. *Why: those keys are written only by operations, so a
  mismatch is a hand edit.*
- **G-W9**: for each op log line with `"op": "close"` and `"mechanical": true`: the item's
  `## Log` has a line `- <that session> (<actor>): closed: done in <sha> (its `Closes: <id>`
  trailer, checked in git)` where `git log -1 --format='%(trailers:key=Closes,valueonly)' <sha>`
  names the item (a commit git does not know fails in a full clone and is trusted in a shallow one)
  and `git merge-base --is-ancestor <sha> HEAD` succeeds, or `... closed: closed in
  session <key> (its ledger entry's rows name it closed)` where that finished ledger entry's
  `rows:` says `<id> (closed` and the `## Log` above that line has no `closed:` line from
  `<key>` and no `reopened:` line from a later session. *Why: a mechanical close is
  housekeeping's, which acts only on recorded evidence; one without it hides a judgement nobody
  recorded.*
