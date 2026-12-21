LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [lint.md](lint.md) first.

#### G-I: Intent guards

- **G-I3**, delegated rulings (only when `[working] decision` is set). Every decision that is not
  `status: deprecated` and has a `ruled_by` key: `ruled_by` is not blank and not `owner`; `actor`
  is not `owner` or `human:<id>` alone (a ruling made on the owner's delegation is `owner asked`;
  `owner` and `human:` in any case, so `Owner` counts);
  and the text above `## Amendments` has the owner's delegating words, then a `## Ruling` heading
  with the ruling under it, neither part empty. A decision without `ruled_by` has no `## Ruling`
  heading. Not read: a delegated ruling recorded with neither (only the transcript can tell),
  whether the words above `## Ruling` are the owner's, whether `ruled_by` names who ruled, and a
  text written with a `## Amendments` line of its own (it reads as a real amendment; § context-engine
  record new and § context-engine ask answer step 2 stop it at the write, whatever `[guards] off`
  names). *Why:
  a ruling stamped `actor: owner`, or quoted as the owner's words, becomes frozen owner intent that
  nobody can amend away (FRAMEWORK §6.5).*
- **G-I4**, duplicate titles (only when `[working] decision` is set). No two decisions that are
  not `status: deprecated` have the same `title`, compared with case ignored and each run of
  spaces read as one space; REJECTED and DEFERRED decisions count. Taking the decisions in id
  order (by number, so 9 before 10), each one after the first of a shared title fails, naming the
  earlier ones. Fix it with `decision supersede <earlier> <later>` when the later replaces the
  earlier, or else retitle one to say how it differs (§ context-engine decision set). Not read:
  titles that differ in a word or in punctuation, two decisions that conflict in meaning under
  different titles, and a superseded decision. *Why: two current records with one title are one
  decision recorded twice (a replacement recorded with the old title and never superseded in) or
  two that conflict; either way `decision find` shows both as standing.*
