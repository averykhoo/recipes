LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine ask new

As `task new` with kind question, default `pri: NEXT`, plus `last_asked:` (null) and
`blocks: [...]` if it blocks items. The body states three parts, and the engine refuses one
that lacks any (with `--body` or `--body-file`; with neither it refuses too): **context**, under
`Context` or `Background`; **two or more options**, one list item (`- A. ...`, `1. ...`, `A)
...`) or `###` heading each, under `Options`, or, where it has neither, one line led by a bold
label (`**A:** ...`) each; and a **recommendation with its reasoning**, at least five words,
or `none` saying which exemption applies (too costly to reach, or it needs human judgement) and
why. A NEEDS CONTEXT question (FRAMEWORK §6.5) recommends `none (needs context): <what is missing>`
and lists no options: the options part is not required of it. A part is a heading (`##
Options`), a bold label naming one of the parts (`**Options:**`) or, in a body that writes none
of its parts as a heading or a bold label, a plain one (`Options:`); any other such line is text
of the part it is in, and only the heading `## Log` ends the body (a `Log:` line is prose). A
line indented to the text of the list item above it is that item's text (a sub-bullet, or a bold
`**Why:**` note), everything under a `###` option is its text, and a line indented past a bold
option is its text, so none of them is another option; beside a list, a bold intro or note
(`**Pick one**`, `**Note:** ...`) is no option either. A `<...>` placeholder counts as nothing.
The template:

```
**Question:** <title>

**Context:** <what led to the question>

**Why owner-only:** <the "who decides" test>

**Options:**

- A. <option>
- B. <option>

**Recommendation:** <the option, and why in a line; or "none (too costly): <why>" or "none (needs human judgement): <why>", or, for NEEDS CONTEXT, "none (needs context): <what is missing>" with no Options part (FRAMEWORK §5.3, §6.5)>

**Blocks:** <ids or none>

## Log
```

Then raise it in chat this session. Ids in `blocks` are not checked to exist (deps are), so
check them yourself. Lint (G-W4) re-checks the three parts on every open question, so one filed
with `task new --kind question`, or edited since, fails until its body states them; a closed
question is history and is not checked.

**Already answered in chat** (`--answered <words>` or `--answered-file <words.md>`, with
`--decision-title <title>`): a question put to the owner through a chat question tool, with no
ask record behind it, that the owner has answered. Check first what § context-engine ask answer
step 1 and 2 check (the words, and for a delegated ruling `--ruling` with `--ruled-by`), and stop
before writing anything if one fails. Then file the question as above, with this default body:

```
**Question:** <title>

Asked in chat and answered there, so it was never open on the board; recorded with `ask new --answered`.

**Blocks:** <ids or none>

## Log
```

and answer it at once, as § context-engine ask answer does, steps 2 to 4, in the same commit (with
`--grant` and no `--decision-title`, its one-off permission steps instead, with this body's last
sentence naming `ask new --answered --grant`). Its
tier cap is not checked: it is closed before the commit, so it never holds a place there. Its
body need not state the three parts: it was asked and answered in chat, and the decision holds
the answer.

**Why:** a question waiting on the owner is a board item, so it is ranked and gets raised, never
buried in prose (FRAMEWORK §5.3). "Why owner-only" makes the asker check that it really is the
owner's call (P8). The context, the options and a reasoned recommendation let the owner answer
in one line without reconstructing the problem; the recommendation is skipped only where it
would cost more than the question is worth, or where no amount of reading can settle it. A question whose recommendation is cheap to undo is not: record it instead as
your own decision, with your own actor and `decision_status: PROVISIONAL` (§ context-engine
record new), and flag it in the close digest. An answer given in chat to a question with no record
is still the owner's words: `--answered` keeps it on the rails `ask answer` uses (a stamped
decision with `actor: owner` and `answers:`, the question closed with `answered:`), where a
decision built by hand needs five keys and a body written right.
