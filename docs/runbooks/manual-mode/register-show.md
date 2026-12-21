LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### context-engine register show

Read the register file named by `[working] register` (the kit's default is `docs/invariants.md`).
Print `register <path>: <N> residual risks`, N counting every entry, retired ones too, and then
`, <M> retired` when M entries are retired. Then, for each `## <id>: <heading>` entry (`RISK-n`,
or a kept register's own prefix), print a blank line, `<id>: <heading>` with the heading as written
(a retired entry's `(retired <session>: <why>)` included), and its `affects`, `why not
eliminated`, `control`, `from`, `merged` and `retired` lines, those it has, each indented two
spaces. A register file that does not exist yet is empty: print `register <path>: 0
residual risks` and say the first `task close` that files a residual creates it (a missing
`[working] register` is still an error). With `--engine`, read instead the `REGISTER.md` inside the installed
`context_engine` package (`<interpreter> -c "import context_engine, os;
print(os.path.dirname(context_engine.__file__))"` prints the directory) and say `engine
<version>` for the path.

**Why:** the register is handed over with the work (P17: regulations 7 and 11 of Singapore's Design for Safety
Regulations). The engine's own
register ships inside the package, so a repo the engine is pointed at can read what the engine
cannot protect it from, without a checkout of the engine (FRAMEWORK §7.4). A retired entry prints
its marker and its `retired:` line, so it does not read as live.
