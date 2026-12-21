LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine banner set

1. Re-read `HANDOFF.md` and recompute the banner hash. If it differs from the one you saw, stop.
   Another session wrote it: read theirs, merge, and start again.
2. Replace the heading and text up to the next `## ` heading with `## Banner (<your key>)`, a
   blank line, and your text; add a blank line after it only if something follows. Keep the
   orientation note's line endings.
3. **The first banner** (the hash you saw was `none`): insert the same block just before the
   orientation note's first `## ` heading, so that heading still ends the banner; with no `## `
   heading, append it after a blank line. Create the orientation note if it does not exist.
4. Before writing, run lint's own G-D1 (the caps of every route that covers the file), G-D5
   (when `[guards] numbers` lists it and it is neither FROZEN nor ACTIVE-PLAN) and G-D8 (the
   orientation note) on the orientation note as it would be. If the new text adds a failure the stored note does not
   already have (match them by guard and message, numbers aside), stop: write nothing, and fix the
   text as the failure's remedy says. A failure already there is lint's to report, not this
   write's. Also G-W14, on the whole new text, not only on what it adds: for each id in it whose prefix is
   a board, baton or pause kind and whose record exists with a `state` other than `open`, stop: write
   nothing; drop the line or rewrite it without the id (cite the decision instead).
5. Say how many lines the old banner had and the new one has. When the old one had 10 or more and
   the new one has fewer than half as many, warn: the lost lines may hold durable facts, which
   belong in a tracked doc. When orient would cut the new banner at its cap, say so.

**Why:** the banner carries exactly one session key, and a later close must not silently erase
another session's banner (FRAMEWORK §5.5 rule 2), nor the durable facts in a long one. The
check before writing is the same one lint runs, so a banner is never stored only for lint to
reject it, a round of fixes later.
