LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [about-decision.md](about-decision.md) first.

### context-engine decision relink

`decision relink <id> <old> <new>` replaces one `code:` link of a decision when the code it
names moves. Refuse, and write nothing, when:
- `<old>` and `<new>` are the same: nothing to do;
- `<new>` does not name code, as § context-engine decision link checks it: a blank, a directory
  or a path outside the repo is refused, so a dead link is never replaced by nothing;
- the id names no decision, or the decision is `status: deprecated` (SUPERSEDED): its links are
  history, and G-T3 does not check them; link the code to the decision that replaced it (one
  `decision link <successor> <new>` per successor);
- `<old>` is not in its `code:`: if it is in another link field, that link is an id, and ids
  never move; otherwise name one of its `code:` links, or add one with `decision link`.

Re-read the file, then replace `<old>` with `<new>` in place in `code:` (if `<new>` is already
there, drop `<old>` and keep `<new>` once). The body and `body_sha` do not change. Log one
`relink` line with fields `["code"]`. **Relink only to where the same behaviour now lives**, in the commit that moves it: if
what the code did is gone, the decision no longer describes the code, so supersede it.

**Why:** a moved file or renamed symbol leaves the link dead, G-T3 red and `why()` answering
from nothing. `code:` is written by an operation, so a hand edit would skip the existence check
and leave no op-log line. Whether the new code carries out the decision is a judgement only a
reader can make; no operation can make it (a residual in the engine's register).
