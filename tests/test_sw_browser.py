"""
Runs the real service worker and page script in headless Chrome.

The site is a small generated one, but `sw.js` comes from `scripts/build_sw.py` and the
template, and every page carries the script block from `head_custom.html`. The server
holds requests open where a test needs one to be slow, so a page that wrongly waits for
the background warm never opens at all, however fast or slow the machine is.

Without a browser these tests are skipped, except in CI, where they fail.
"""

import os
import re
import time
from pathlib import Path
from typing import Callable
from typing import Dict
from typing import Iterable

import pytest

from scripts.annotations import annotate
from scripts.build_sw import build
from scripts.sw_browser import CHROME_VARIABLE
from scripts.sw_browser import NewWorkerLeftWaiting
from scripts.sw_browser import Session
from scripts.sw_browser import find_chrome
from scripts.sw_browser import load_site

REPO_ROOT = Path(__file__).resolve().parent.parent
REAL_TEMPLATE = REPO_ROOT / 'scripts' / 'sw_template.js'
REAL_HEAD = REPO_ROOT / '.jekyll-build' / '_includes' / 'head_custom.html'

# Named as files. The last three are awkward in a URL, and are listed again as links.
PAGES = ['index.html'] + [f'p{i:02}.html' for i in range(20)] + ["mum's 1 (old).html", '100% rye.html', 'crème brûlée.html']
AWKWARD_LINKS = ["mum's 1 (old).html", '100%25 rye.html', 'crème brûlée.html']

# Chrome waits this long for a stuck request before it sends another for the same page,
# and the warm gives up on one after as long, so a visit that opened later was held up.
HELD_UP_AFTER = 18.0

# One retry only: more would hide a worker that takes over just some of the time.
ATTEMPTS = 2


@pytest.fixture(scope='module')
def chrome() -> str:
    executable = find_chrome()
    if executable:
        return executable
    message = f'no Chrome found (set {CHROME_VARIABLE})'
    if os.environ.get('CI'):
        pytest.fail(message)
    pytest.skip(message)


@pytest.fixture
def make_build(tmp_path: Path) -> Callable[..., Dict[str, bytes]]:
    """
    Builds the site. Each page shows a version, 'v1' unless `versions` says otherwise.
    `template` replaces the service worker template.
    """
    script = re.search(r'<script>.*?</script>', REAL_HEAD.read_text(encoding='utf-8'), re.DOTALL).group(0)
    count = 0

    def _build(versions: Dict[str, str], template: Path = REAL_TEMPLATE) -> Dict[str, bytes]:
        nonlocal count
        count += 1
        root = tmp_path / f'build-{count}'
        root.mkdir()
        (root / 'style.css').write_text('body { margin: 1rem }', encoding='utf-8')
        for page in PAGES:
            (root / page).write_text(
                f'<!doctype html><html><head><meta charset="utf-8"><title>{page}</title>'
                f'<link rel="stylesheet" href="/recipes/style.css">{script}</head>'
                f'<body>{page} {versions.get(page, "v1")}</body></html>', encoding='utf-8')
        build(root, template)
        return load_site(root)

    return _build


@pytest.fixture
def run(chrome, capsys, request) -> Callable[..., None]:
    """
    Runs a scenario in a new browser.

    It starts again only if Chrome was seen to leave the new worker waiting, and says so.
    Every other failure is a failure.
    """

    def _run(files: Dict[str, bytes], scenario: Callable[[Session], None]) -> None:
        for attempt in range(1, ATTEMPTS + 1):
            try:
                with Session(chrome, files) as session:
                    scenario(session)
                return
            except NewWorkerLeftWaiting as err:
                message = f'attempt {attempt} of {ATTEMPTS}, Chrome left the new worker waiting: {err}'
                with capsys.disabled():
                    print(f'\nRETRY: {message}')
                    annotate('warning', f'RETRY {request.node.name}', message)
        pytest.fail(f'The new worker was left waiting in all {ATTEMPTS} attempts; does it still call skipWaiting()?')

    return _run


def everything(version: str) -> Dict[str, str]:
    return {page: version for page in PAGES}


def open_first_build(session: Session) -> None:
    """The first launch, up to where every page is saved and the open page is settled under the worker."""
    session.browser.go('')
    session.wait_opened('', since=0)
    session.wait_warm()
    session.visit('p00.html')
    session.wait_controlled()
    # The page asks once its own look for a new build is over. A build deployed before that
    # could be missed: the browser does not start a second look during the first.
    wait_warm_requested(session)


def wait_warm_requested(session: Session) -> None:
    session.wait_until('the page to ask for the warm', lambda: session.browser.run('window.__sent.includes("WARM_PAGES")'))


def pages_requested(session: Session, since: int) -> Iterable[str]:
    return sorted(request.page for request in session.server.requests[since:])


def test_a_new_build_opens_and_its_warm_does_not_hold_up_navigation(make_build, run):
    first, second = make_build({}), make_build(everything('v2'))

    def scenario(session: Session) -> None:
        open_first_build(session)
        opened = len(session.browser.opened)
        # From here on only the open page and the one tapped below get an answer.
        session.server.hold(lambda page: page not in ('p00.html', 'p15.html'))
        session.new_build_lands(second)
        assert session.wait_new_build_opened('p00.html', opened) == 'p00.html v2'

        session.wait_until('the warm to start', session.server.held)
        assert session.visit('p15.html') == 'p15.html v2'
        assert session.server.held(), 'the warm was not in progress during the visit'

        session.server.release()
        session.wait_warm()

    run(first, scenario)


def test_the_warm_saves_every_page_once(make_build, run):
    def scenario(session: Session) -> None:
        session.browser.go('')
        session.wait_opened('', since=0)
        session.wait_warm()

        for page, worker_restarts in (('p03.html', False), ('p04.html', True)):
            if worker_restarts:
                # As the browser does with an idle worker, which loses its variables.
                session.browser.command('ServiceWorker.stopAllWorkers')
            before = len(session.server.requests)
            session.visit(page)
            wait_warm_requested(session)
            # A repeated warm would send its first requests at once.
            time.sleep(1)
            assert pages_requested(session, before) == [page]

    run(make_build({}), scenario)


def test_pages_never_visited_open_with_the_server_down(make_build, run):
    def scenario(session: Session) -> None:
        session.browser.go('')
        session.wait_opened('', since=0)
        session.wait_warm()
        session.server.go_down()
        assert session.visit('p07.html') == 'p07.html v1'
        for link, page in zip(AWKWARD_LINKS, PAGES[-3:]):
            assert session.visit(link) == f'{page} v1'

    run(make_build({}), scenario)


def test_opening_the_page_whose_warm_request_hangs(make_build, run):
    def scenario(session: Session) -> None:
        # Only the first request for the page hangs, and that one is the warm's.
        session.server.hold(lambda page: page == 'p09.html' and len(session.server.requests_for(page)) == 1)
        session.browser.go('')
        session.wait_opened('', since=0)
        warm_request = session.wait_until('the warm to reach the page', session.server.held)[0]

        assert session.visit('p09.html') == 'p09.html v1'
        waited = time.monotonic() - warm_request.started
        assert waited < HELD_UP_AFTER, f'the visit waited for the hung warm request ({waited:.1f} s)'
        assert not warm_request.finished
        assert len(session.server.requests_for('p09.html')) == 2

    run(make_build({}), scenario)


def test_hung_warm_requests_do_not_stop_the_warm(make_build, run, tmp_path):
    source, count = re.subn(r'^const WARM_FETCH_TIMEOUT_MS = \d+;$', 'const WARM_FETCH_TIMEOUT_MS = 3000;',
                            REAL_TEMPLATE.read_text(encoding='utf-8'), flags=re.MULTILINE)
    assert count == 1, 'WARM_FETCH_TIMEOUT_MS was not found in the template'
    template = tmp_path / 'short_timeout.js'
    template.write_text(source, encoding='utf-8')
    # One for each of the warm's parallel fetches, so that nothing is left to do the rest
    # unless they are given up on.
    hung = ['p02.html', 'p03.html', 'p04.html', 'p05.html']

    def scenario(session: Session) -> None:
        session.server.hold(lambda page: page in hung)
        session.browser.go('')
        session.wait_opened('', since=0)
        session.wait_until('the warm to save the other pages', lambda: session.unsaved_pages() == hung)
        assert sorted(request.page for request in session.server.held()) == hung

    run(make_build({}, template), scenario)


def test_the_warm_starts_nothing_while_a_page_is_being_opened(make_build, run):
    def scenario(session: Session) -> None:
        # The warm's first requests are held, and then the visit, which must be the only one
        # still waiting when the warm could go on.
        warm = session.server.hold(lambda page: page != 'index.html')
        session.browser.go('')
        session.wait_opened('', since=0)
        session.wait_until('all the parallel warm requests', lambda: len(session.server.held()) == 4)

        session.server.hold(lambda page: page == 'p15.html')
        opened = len(session.browser.opened)
        session.browser.tap('p15.html')
        session.wait_until('the visit to reach the server', lambda: session.server.requests_for('p15.html'))
        before = len(session.server.requests)

        warm.set()
        session.wait_until('the warm requests to be answered', lambda: len(session.server.unanswered()) == 1)
        # The next ones would follow at once.
        time.sleep(1)
        assert pages_requested(session, before) == []

        session.server.release()
        assert session.wait_opened('p15.html', opened) == 'p15.html v1'
        session.wait_warm()

    run(make_build({}), scenario)


def test_a_link_tapped_as_a_new_build_arrives_still_opens(make_build, run):
    first, second = make_build({}), make_build(everything('v2'))

    def scenario(session: Session) -> None:
        open_first_build(session)
        opened = len(session.browser.opened)
        session.browser.run(f'''window.__onNewBuild = () => {{
            sessionStorage.setItem('tapped', 'yes');
            {session.browser.tap_script('p11.html')};
        }}''')
        session.new_build_lands(second)
        assert session.wait_new_build_opened('p11.html', opened) == 'p11.html v2'
        assert session.browser.run('sessionStorage.getItem("tapped")') == 'yes'

    run(first, scenario)


def test_changed_pages_show_after_a_second_deploy(make_build, run):
    first, second = make_build({}), make_build({'p05.html': 'v2', 'p13.html': 'v2'})

    def scenario(session: Session) -> None:
        open_first_build(session)
        opened = len(session.browser.opened)
        session.new_build_lands(second)
        assert session.wait_new_build_opened('p00.html', opened) == 'p00.html v1'

        assert session.visit('p05.html') == 'p05.html v2'
        session.wait_warm()
        session.server.go_down()
        assert session.visit('p13.html') == 'p13.html v2'
        assert session.visit('p14.html') == 'p14.html v1'

    run(first, scenario)
