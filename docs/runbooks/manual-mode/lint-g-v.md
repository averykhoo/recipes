LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) and [lint.md](lint.md) first.

#### G-V: Verification-state guards

- **G-V5**: where `[gate] require` names a scope and `[guards] tests` names roots, list the repo's files
  (`git ls-files --cached --others --exclude-standard`) under those roots: each must match the required
  scope (its `include` and not its `exclude`). One it leaves out is red, naming the scope and the file. Off
  while `require` or `tests` is empty, and outside a git work tree. *Why: a test is code, so a commit adding
  or changing one must need a green gate run; a scope that excludes tests would let it through. A test that
  reads prose or records goes in the scope's `readers`, never out of the scope.*
