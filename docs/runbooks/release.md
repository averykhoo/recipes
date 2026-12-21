---
type: Runbook
title: "Release: tag, publish, confirm, and the fresh-user install trial"
source: FRAMEWORK §7.5, §6.8
created: 2026-10-13
mode: replaced
liveness: LIVING
---

# Release

How a version reaches its users and is shown to work for a stranger. **A release is its own
session**, after the work it ships: the working session closes and pushes as
[procedures.md § Push and CI](procedures.md#push-and-ci-68) says, and its watcher reports
green. The release session then tags that pushed commit. Its tag push is still a push (asked
for, gated, watched), and the one push a session makes while open: the tag names a commit
older than the session, already on `main` and green on CI, never `HEAD`, which holds the
release session's own open stub. This file adds only what a release needs on top. The repo's
values (its version file, build and publish steps, package index, distribution name and
declared floor) are in its `CLAUDE.md`. A repo that publishes nothing keeps this file unused.

## The release session, in order

| # | Do | Why |
|---|---|---|
| 1 | The working session closes and pushes ([procedures.md § Push and CI](procedures.md#push-and-ci-68)); wait for its watcher's verdict | a tag on an unverified commit releases it |
| 2 | The release session starts as any session does ([procedures.md § Session start](procedures.md)); the owner's ask for the tag push is its permission | a tag push reaches users; it is the owner's call |
| 3 | Pick the commit: the pushed one, green on CI, on `main`, older than this session; never `HEAD` | `HEAD` holds this session's open stub, which nobody should pull yet |
| 4 | Tag, publish, confirm (below) | the version must be live before anyone is told |
| 5 | The fresh-user install trial (below), then the verifier, the evidence and the board items (§ After the trial) | a release is not done until a stranger can install and use it |
| 6 | Close the release session and push `main` as procedures.md § Push and CI says: the close carries the evidence and the working push's verdict; the tag's verdict is in the digest | the evidence reaches others closed, like any other push |

## Tag, publish, confirm

| Do | Why |
|---|---|
| Before tagging: CI is green on exactly the commit to be tagged, an older commit already on `main`, never `HEAD` | a tag on an unverified commit releases it |
| The version is new. A version already on the index is never reused, and a pushed tag is never moved | users and caches already hold what that version meant |
| Tag that commit by hash (`git tag <name> <sha>`) and push only the tag (`git push origin <name>`), with the session still open; key the watcher on the tagged commit and the tag name, and have it follow the release run through its upload step | a release run that fails at upload can look like success from the tag |
| Confirm the version is live on the index (PyPI: `https://pypi.org/pypi/<dist>/<version>/json` returns 200) | a green run is not yet a published release |

## The fresh-user install trial

Every published release, once it is live, gets a background agent that installs the published
artifact the way a stranger would. Its brief says:

- **A blank environment** at the declared floor (the oldest supported runtime); install
  `<dist>==<version>` from the index and nothing else, and record what the installer pulled in.
- **Outside the repo,** and confirm the package loads from that environment, not the checkout.
- **Only what a user has:** the index page, the README, `--help` or `help()`, docstrings and
  error messages. Run the quickstart verbatim, then a realistic first hour: the main uses, saving
  and reopening, bad input, the documented options. Reading the repo is allowed only to confirm a
  suspected bug, and is labelled.
- **Probes as files,** kept beside a report written as it goes ([fan-out.md](fan-out.md)).
- **Every finding classed** `BROKEN` (with a minimal repro), `CONFUSING / DOC GAP`, or `WORKS`.
- **Clean up:** remove the environment, confirm it is gone, delete the temp directory, and leave
  nothing running.

## After the trial

| Do | Why |
|---|---|
| Have a verifier agent (not the trial agent) re-run every `BROKEN` repro against the source; the coordinator reads its report and makes the call | an agent's report is evidence, not a finding (FRAMEWORK §6.6) |
| Put the trial in a tracked evidence doc the same hour, and file a board item for each `BROKEN` or `CONFUSING` finding | scratch is throwaway space: anything kept only there is lost (P10) |
| Fix everything `BROKEN` and release it as the next patch version | a published version cannot be repaired in place |
