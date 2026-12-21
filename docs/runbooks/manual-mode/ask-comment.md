LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine ask comment

The owner spoke on an open question without answering it ("A, but not yet"). The question must be open
and the words non-empty. Take the words verbatim (CRLF read as LF, outer blank lines stripped), and in
the question's body add the entry under `## Owner words` at level 2, creating the section above
`## Log` if it is missing (the Log stays last):

```
- <key> (<date>), the owner's words, verbatim (recorded by <actor>):

  > <line 1 of the words>
  >
  > <line 2>
```

Quote every line, a blank one as `  >`, so no line of theirs opens a part or a heading and a record id in
them is not a citation. Refuse if adding the section would change any other part of the question
(the parts of its body: a question that writes its parts as `#` level-1 headings would read the section
into its last part; rewrite them at level 2 first). Set `last_asked: <key>` as `ask later` does, append
`- <key> (<actor>): owner words recorded under ## Owner words (sha256 <first 12 hex of the words' hash>); still open`
to the Log, and leave `state: open`. `task section` refuses `## Owner words` on a question, so the words are only
ever appended. A later `ask answer` quotes the final answer as always and adds one line citing
`<id> § Owner words`.

**Why:** a partial answer is owner intent, so it is recorded verbatim at once (FRAMEWORK §6.2), but it is not
an answer, so the question stays open (§5.3). It is a milestone (§5.5 rule 4): the words exist in one transcript
until committed.
