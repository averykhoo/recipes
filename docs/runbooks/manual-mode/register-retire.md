LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine register retire

`register retire <id> --why "<why>"`, or `--into <id>` to merge it into another entry, retires
an entry in place. It is never deleted.

1. Refuse, writing nothing, when:
   - `[working] register` is not set;
   - `--why` holds a line break or a round bracket;
   - `--why` is empty and there is no `--into`;
   - the register has no entry `<id>`, or no file yet;
   - the entry is already retired: its heading says `(retired ...)`, or it has a `retired:` line.
     A retirement is final.
   - With `--into <target>`: the target is `<id>` itself, is not in the register, or is retired.
2. The reason is `<why>`. With `--into <target>` it is `merged into <target>`, then `, <why>`
   when a why is given.
3. Rewrite the entry's heading `## <id>: <risk>` as `## <id>: (retired <session>: <reason>) <risk>`.
4. After the entry's last `- **<field>:**` line, add `- **retired:** session <session> (<actor>):
   <reason>; kept so its id is never reused`.
5. With `--into`, go to the target's entry. If it has a `- **merged:**` line, extend that line with
   `; <id> folded into this entry, session <session>`. If it has none, add `- **merged:** <id> folded
   into this entry, session <session>` after its last field line.
6. Change no other byte. A CRLF file is written back LF.
7. Log one op line: `op: register.retire`, `id` the entry, `path` the register, `fields:
   ["retired"]`. With `--into`, log a second line: `id` the target, `fields: ["merged"]`. This is
   not a milestone: the next commit carries it.

**Why:** an id is never reused (FRAMEWORK P3, §7.4). So an entry that is no longer live, a
duplicate or one folded into another, stays in the file, and it must not read as live:
- the heading says so to a reader of plain git;
- the `retired:` line says who retired it, when and why;
- `register show` prints both.

The marker is parsed off the heading, so the entry's risk is unchanged, and G-W13 and a re-close
still match a task's residual to it. G-W13 fails an entry whose heading and `retired:` line
disagree, so a retirement half done by hand shows. The reason is one line without brackets
because the marker is found by its brackets.
