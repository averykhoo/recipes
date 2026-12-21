LIVING. One part of [manual-mode.md](../manual-mode.md), generated from this directory: edit here, never there. Read [common.md](common.md) first.

### The two hashes

- **Body hash (`body_sha`)**, for append-only records: take the body (everything after the
  frontmatter's closing `---` line). Cut it at the first line that is exactly `## Amendments`
  (trailing spaces allowed) if there is one. Convert CRLF to LF, strip leading and trailing
  newline characters (only `\n`: a line of spaces stays in), and add one `\n`. Then
  `sha256:` + the full hex SHA-256 of those UTF-8 bytes. A record with `corrected:` lines is
  hashed with its corrections undone first (§ context-engine record correct), so the hash always
  pins the words as typed. *Why: it makes "verbatim" checkable. Rewriting an owner's words
  changes the hash (G-D10), and amendments sit below the cut so they never break it.*
- **Banner hash**: take the `## Banner (<key>)` heading line through to the next `## ` heading,
  or to the end of the file if there is none. Convert to LF and strip leading and trailing `\n` characters. Then `sha256:` + the **first 16** hex
  characters. *Why: `banner set` must refuse when another session rewrote the banner since you
  read it (FRAMEWORK §5.5 rule 2).*

By hand: `printf '%s\n' "$text" | sha256sum` (Git Bash), or
`Get-FileHash -Algorithm SHA256` on a file holding exactly the canonical bytes (PowerShell).
The hex is **lowercase**: `Get-FileHash` and `certutil -hashfile` print uppercase, so lower it.
The bytes are UTF-8 **without a BOM**: PowerShell 5.1's `-Encoding utf8` writes one, so write
the file another way (the Write tool, or `[IO.File]::WriteAllText(path, text)`). *Why: a
different case or one extra BOM gives a hash that never matches the engine's.*
