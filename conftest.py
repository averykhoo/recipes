"""Makes the repository root importable so `recipe_parser` resolves during tests."""

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.annotations import MAX_ANNOTATIONS_PER_STEP
from scripts.annotations import format_annotation
from scripts.annotations import in_github_actions


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Keeps what a failed browser test noted down, for its annotation."""
    outcome = yield
    if call.excinfo:
        outcome.get_result().evidence = getattr(call.excinfo.value, 'evidence', None)


def pytest_terminal_summary(terminalreporter):
    """In GitHub Actions, annotates each failure. Runs once pytest has stopped capturing output."""
    failures = terminalreporter.stats.get('failed', []) + terminalreporter.stats.get('error', [])
    if not in_github_actions() or not failures:
        return

    lines = []
    if len(failures) > MAX_ANNOTATIONS_PER_STEP:
        names = '\n'.join(report.nodeid for report in failures)
        lines.append(format_annotation('error', f'{len(failures)} tests failed', names))
    for report in failures:
        crash = getattr(report.longrepr, 'reprcrash', None)
        problem = f'{crash.message}\n({crash.path}:{crash.lineno})' if crash else report.longreprtext
        state, log = getattr(report, 'evidence', None) or ('', report.longreprtext if crash else '')
        lines.append(format_annotation('error', report.nodeid, problem, state, log))

    terminalreporter.ensure_newline()
    for line in lines:
        terminalreporter.write_line(line)
