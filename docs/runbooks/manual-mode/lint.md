LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine lint

Check every record, then the working state. `--working` does only the second half, and the
first bullet's check that every record parses.

- **schema**: every record in a kind's directory whose name starts with its id parses (UTF-8,
  valid YAML, a closing `---`), has the right `type` and `id`, every required key, enum values in
  range, values of the declared type, and an OKF `status` from draft/stable/deprecated. A record
  that does not parse fails here by name, and every other guard passes over it. *Why: a hand
  edit is legal, so one left half-done is a failure naming the file, never a crash of lint or
  of a commit that does not carry it.*

Each guard family's rules are its own file, after this one: [lint-g-d.md](lint-g-d.md), [lint-g-w.md](lint-g-w.md), [lint-g-t.md](lint-g-t.md), [lint-g-i.md](lint-g-i.md), [lint-g-v.md](lint-g-v.md), [lint-g-r.md](lint-g-r.md).

A guard id listed in `[guards] off` is not reported (only ids lint reports may be listed), and
the write-time stops that check the same rule are off with it (among them G-I1 and G-I2 in
§ context-engine record new for a story, G-I3 there and in § context-engine ask answer for a
decision, G-W4 in § context-engine ask new, G-D4 for `stale_after` in § context-engine record
new, task set and decision set). Two stops are no guard's twin and stay on: the
`## Amendments` stop of record new and ask answer, and record new's stop on a decision given a
`status` key, `decision_status: SUPERSEDED`, `supersedes` or `superseded_by`. A path listed in `[guards]` that does not exist is
itself a failure.

**Why:** lint is the check on the stored files. It catches what a write-time refusal cannot: hand edits, and
records that were valid when written but stale now. A non-empty result is a failure (exit 1).
