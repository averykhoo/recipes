"""
Drives the site's service worker in real headless Chrome, with the standard library only.

`tests/test_sw_browser.py` uses the classes here against a small generated site. Run as a
script, this module checks a finished build instead: it serves the built site under
/recipes/ and checks that the worker takes over, that the background warm saves every
page in the manifest, and that a page nobody has opened still opens with the server down.

Everything is judged by what the server was asked for, what the browser cached and which
page it ended up on. The time limits only stop a broken worker from hanging the run.

Usage (from the repository root, after `scripts/build_sw.py`):

    python -m scripts.sw_browser

Chrome is looked for in the usual places. Set CHROME_BIN to use a particular one.
"""

import argparse
import base64
import hashlib
import html
import http.client
import json
import os
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Any
from typing import Callable
from typing import Dict
from typing import List
from typing import Optional
from typing import Set
from urllib.parse import unquote
from urllib.parse import urlsplit

from scripts.annotations import annotate
from scripts.annotations import without_commands

# --- Configuration ---

DEFAULT_SITE_DIR = Path(__file__).resolve().parent.parent / '.jekyll-build' / '_site'

# The site is served where GitHub Pages serves it, since the page script looks for this.
BASE_PATH = '/recipes/'

CHROME_VARIABLE = 'CHROME_BIN'

# How long to wait for something that normally takes well under a second. Generous,
# because it is only ever used up when the check is going to fail.
STEP_TIMEOUT = 30.0

# How long a new worker may sit fully installed before it counts as left waiting.
LEFT_WAITING_AFTER = 8.0

CONTENT_TYPES = {
    '.html': 'text/html; charset=utf-8',
    '.js': 'text/javascript',
    '.mjs': 'text/javascript',
    '.css': 'text/css',
    '.json': 'application/json',
    '.svg': 'image/svg+xml',
    '.png': 'image/png',
    '.ico': 'image/x-icon',
}

# Runs in every page before the page's own scripts. It records the messages the page
# sends to the worker, and lets a check act at the moment a new build takes over, just
# before the page itself hears about it.
PAGE_HOOK = '''
if (navigator.serviceWorker) {
    window.__sent = [];
    const send = ServiceWorker.prototype.postMessage;
    ServiceWorker.prototype.postMessage = function (message, ...rest) {
        window.__sent.push(message && message.type);
        return send.call(this, message, ...rest);
    };
    for (const type of ['controllerchange', 'message']) {
        navigator.serviceWorker.addEventListener(type, () => {
            const action = window.__onNewBuild;
            window.__onNewBuild = null;
            if (action) {
                action();
            }
        });
    }
}
'''


# --- Errors ---

class CheckFailed(AssertionError):
    """The site did not do what it should."""


class NewWorkerLeftWaiting(Exception):
    """
    Chrome installed the new worker but did not activate it, though no request held it back.

    Chrome does this now and then even to a worker that has called skipWaiting(), so a
    check may start again. If it happens every time, the worker itself is at fault.
    """


class PageBusy(Exception):
    """The page could not answer, usually because it is being replaced by another."""


# --- Journal ---

class Journal:
    """What the server and the browser did, in order, for the log of a failed check."""

    def __init__(self) -> None:
        self._start = time.monotonic()
        self._lines: List[str] = []

    def add(self, source: str, text: str) -> None:
        self._lines.append(f'{time.monotonic() - self._start:8.3f}  {source:<8} {text}')

    def tail(self, count: int = 250) -> str:
        skipped = max(0, len(self._lines) - count)
        head = [f'... {skipped} earlier lines left out'] if skipped else []
        return '\n'.join(head + self._lines[skipped:])


# --- Server ---

@dataclass
class PageRequest:
    """A request for an html page, as the server saw it."""
    page: str
    started: float
    held: bool = False
    finished: bool = False


class SiteServer:
    """
    Serves a site from memory the way GitHub Pages does (ETags and a ten-minute max-age),
    and can hold page requests open for as long as a check wants.
    """

    def __init__(self, files: Dict[str, bytes], journal: Journal) -> None:
        self.files = files
        self.requests: List[PageRequest] = []
        self._journal = journal
        self._lock = threading.Lock()
        self._connections: Set[socket.socket] = set()
        self._should_hold: Callable[[str], bool] = lambda page: False
        self._released = threading.Event()
        self._holds: List[threading.Event] = [self._released]
        self._up = True

        site = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'

            def log_message(self, *args: Any) -> None:
                pass

            def do_GET(self) -> None:
                site._respond(self)

        class Server(ThreadingHTTPServer):
            daemon_threads = True
            request_queue_size = 128

            def process_request(self, request: Any, client_address: Any) -> None:
                with site._lock:
                    site._connections.add(request)
                super().process_request(request, client_address)

            def shutdown_request(self, request: Any) -> None:
                with site._lock:
                    site._connections.discard(request)
                super().shutdown_request(request)

            def handle_error(self, request: Any, client_address: Any) -> None:
                # The browser dropping a connection is normal here. Anything else is not.
                error = sys.exc_info()[1]
                if not isinstance(error, OSError):
                    journal.add('server', f'ERROR {error!r}')

        self._httpd = Server(('127.0.0.1', 0), Handler)
        self.origin = f'http://127.0.0.1:{self._httpd.server_port}'
        threading.Thread(target=self._httpd.serve_forever, args=(0.05,), daemon=True).start()

    def _find(self, path: str) -> Optional[str]:
        """The file GitHub Pages would serve for a decoded path below the base path."""
        for name in (path + 'index.html' if path == '' or path.endswith('/') else path, path + '.html'):
            if name in self.files:
                return name
        return None

    def _respond(self, handler: BaseHTTPRequestHandler) -> None:
        path = unquote(urlsplit(handler.path).path)
        name = self._find(path[len(BASE_PATH):]) if path.startswith(BASE_PATH) else None

        if name is None:
            self._journal.add('server', f'404 {path}')
            handler.send_response(404)
            handler.send_header('Content-Length', '0')
            handler.end_headers()
            return

        request = None
        if name.endswith('.html'):
            with self._lock:
                request = PageRequest(name, time.monotonic())
                self.requests.append(request)
                request.held = self._should_hold(name)
                released = self._released
            if request.held:
                self._journal.add('server', f'holding {name}')
                released.wait()

        body = self.files[name]
        tag = f'"{hashlib.md5(body).hexdigest()}"'
        status = 304 if handler.headers.get('If-None-Match') == tag else 200
        try:
            handler.send_response(status)
            handler.send_header('ETag', tag)
            handler.send_header('Cache-Control', 'max-age=600')
            if status == 200:
                handler.send_header('Content-Type', CONTENT_TYPES.get(Path(name).suffix, 'application/octet-stream'))
                handler.send_header('Content-Length', str(len(body)))
            handler.end_headers()
            if status == 200:
                handler.wfile.write(body)
        finally:
            if request:
                request.finished = True
            self._journal.add('server', f'{status} {name}{" (was held)" if request and request.held else ""}')

    def publish(self, files: Dict[str, bytes]) -> None:
        self._journal.add('server', '--- a new build is deployed ---')
        self.files = files

    def hold(self, should_hold: Callable[[str], bool]) -> threading.Event:
        """
        Holds each later page request that `should_hold` picks, until `release` is called.

        Requests held already stay held.

        :return: an event that, when set, answers the requests held by this call alone
        """
        with self._lock:
            self._should_hold = should_hold
            self._released = threading.Event()
            self._holds.append(self._released)
            return self._released

    def release(self) -> None:
        with self._lock:
            self._should_hold = lambda page: False
            for released in self._holds:
                released.set()

    def requests_for(self, page: str) -> List[PageRequest]:
        return [request for request in list(self.requests) if request.page == page]

    def held(self) -> List[PageRequest]:
        return [request for request in list(self.requests) if request.held and not request.finished]

    def unanswered(self) -> List[PageRequest]:
        return [request for request in list(self.requests) if not request.finished]

    def go_down(self) -> None:
        """Refuses new connections and cuts the open ones."""
        if not self._up:
            return
        self._up = False
        self._journal.add('server', '--- the server goes down ---')
        self._httpd.shutdown()
        self._httpd.server_close()
        with self._lock:
            connections = list(self._connections)
        for connection in connections:
            try:
                connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        self.release()


# --- Browser ---

def find_chrome() -> Optional[str]:
    """
    Finds a Chrome or Chromium to run.

    :return: path to the executable, or None if there is none in the usual places
    :raises FileNotFoundError: if CHROME_BIN is set but does not name an executable
    """
    chosen = os.environ.get(CHROME_VARIABLE)
    if chosen:
        found = shutil.which(chosen)
        if not found:
            raise FileNotFoundError(f'{CHROME_VARIABLE} is set to {chosen!r}, which is not an executable')
        return found

    for name in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'):
        found = shutil.which(name)
        if found:
            return found

    for variable in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA'):
        for relative in ('Google/Chrome/Application/chrome.exe', 'Chromium/Application/chrome.exe'):
            path = Path(os.environ.get(variable) or '.') / relative
            if path.is_file():
                return str(path)
    return None


class DevToolsSocket:
    """The little of the WebSocket protocol that Chrome's DevTools endpoint needs."""

    def __init__(self, url: str) -> None:
        parts = urlsplit(url)
        self._socket = socket.create_connection((parts.hostname, parts.port), timeout=STEP_TIMEOUT)
        key = base64.b64encode(os.urandom(16)).decode()
        self._socket.sendall((f'GET {parts.path} HTTP/1.1\r\nHost: {parts.netloc}\r\nUpgrade: websocket\r\n'
                              f'Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n'
                              f'Sec-WebSocket-Version: 13\r\n\r\n').encode())
        self._stream = self._socket.makefile('rb')
        status = self._stream.readline()
        if b' 101 ' not in status:
            raise ConnectionError(f'DevTools refused the connection: {status!r}')
        while self._stream.readline().strip():
            pass
        self._socket.settimeout(None)
        self._lock = threading.Lock()

    def send(self, payload: bytes, opcode: int = 1) -> None:
        mask = os.urandom(4)
        size = len(payload)
        if size < 126:
            header = struct.pack('!BB', 0x80 | opcode, 0x80 | size)
        elif size < 65536:
            header = struct.pack('!BBH', 0x80 | opcode, 0x80 | 126, size)
        else:
            header = struct.pack('!BBQ', 0x80 | opcode, 0x80 | 127, size)
        masked = bytes(byte ^ mask[i % 4] for i, byte in enumerate(payload))
        with self._lock:
            self._socket.sendall(header + mask + masked)

    def _read(self, size: int) -> bytes:
        data = self._stream.read(size)
        if len(data) < size:
            raise ConnectionError('DevTools closed the connection')
        return data

    def receive(self) -> bytes:
        message = b''
        while True:
            first, second = self._read(2)
            size = second & 0x7F
            if size == 126:
                size = struct.unpack('!H', self._read(2))[0]
            elif size == 127:
                size = struct.unpack('!Q', self._read(8))[0]
            payload = self._read(size)
            opcode = first & 0x0F
            if opcode == 8:
                raise ConnectionError('DevTools closed the connection')
            if opcode == 9:
                self.send(payload, opcode=10)
            elif opcode in (0, 1, 2):
                message += payload
                if first & 0x80:
                    return message

    def close(self) -> None:
        try:
            self._socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self._socket.close()


@dataclass
class OpenedPage:
    """A page the browser's tab moved to."""
    page: str
    loaded: bool = False
    failed: bool = False


class Browser:
    """One tab of a headless Chrome with its own empty profile."""

    def __init__(self, executable: str, origin: str, journal: Journal) -> None:
        self.opened: List[OpenedPage] = []
        self._origin = origin
        self._journal = journal
        self._answers: Dict[int, dict] = {}
        self._last_id = 0
        self._last_states: Dict[str, str] = {}
        self._arrived = threading.Condition()
        self._gone = False
        self._devtools: Optional[DevToolsSocket] = None
        self._process: Optional[subprocess.Popen] = None
        self._profile = Path(tempfile.mkdtemp(prefix='sw-browser-'))
        try:
            self._start(executable)
        except BaseException:
            self._journal.add('browser', f'did not start; its own output:\n{self.output()}')
            self.close()
            raise

    def _start(self, executable: str) -> None:
        arguments = [
            executable,
            '--headless=new',
            '--remote-debugging-port=0',
            f'--user-data-dir={self._profile}',
            '--no-first-run',
            '--no-default-browser-check',
            '--no-proxy-server',
            '--disable-extensions',
            '--disable-sync',
            '--disable-component-update',
            '--disable-background-networking',
            '--disable-breakpad',
            # Nothing outside the test server is reachable, so no check depends on it.
            '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1',
        ]
        options: Dict[str, Any] = {}
        if os.name == 'posix':
            # Its own process group, so that close() can stop it with all its children.
            options['start_new_session'] = True
            # CI machines and containers often forbid the sandbox and have a tiny /dev/shm.
            # The only pages opened are our own.
            if os.environ.get('CI') or os.geteuid() == 0:
                arguments += ['--no-sandbox', '--disable-dev-shm-usage']

        with open(self._profile / 'output.log', 'wb') as output:
            self._process = subprocess.Popen(arguments + ['about:blank'], stdin=subprocess.DEVNULL, stdout=output,
                                             stderr=output, **options)

        self._devtools = DevToolsSocket(self._tab_url())
        threading.Thread(target=self._listen, daemon=True).start()
        for domain in ('Page', 'Runtime', 'Log', 'ServiceWorker'):
            self.command(f'{domain}.enable')
        self.command('Page.addScriptToEvaluateOnNewDocument', source=PAGE_HOOK)

    def _tab_url(self) -> str:
        """Waits for Chrome to come up, and returns the DevTools address of its tab."""
        port_file = self._profile / 'DevToolsActivePort'
        deadline = time.monotonic() + 2 * STEP_TIMEOUT
        while time.monotonic() < deadline:
            if self._process.poll() is not None:
                raise RuntimeError(f'Chrome exited at once with code {self._process.returncode}')
            try:
                port = int(port_file.read_text().split('\n')[0])
                connection = http.client.HTTPConnection('127.0.0.1', port, timeout=STEP_TIMEOUT)
                try:
                    connection.request('GET', '/json/list')
                    targets = json.loads(connection.getresponse().read())
                finally:
                    connection.close()
                for target in targets:
                    if target['type'] == 'page':
                        return target['webSocketDebuggerUrl']
            except (OSError, ValueError, http.client.HTTPException):
                pass
            time.sleep(0.05)
        raise RuntimeError('Chrome did not open its DevTools port')

    def output(self) -> str:
        try:
            return (self._profile / 'output.log').read_text(encoding='utf-8', errors='replace')[-3000:]
        except OSError as err:
            return f'(not readable: {err})'

    # --- DevTools ---

    def _listen(self) -> None:
        try:
            while True:
                message = json.loads(self._devtools.receive())
                with self._arrived:
                    if 'id' in message:
                        self._answers[message['id']] = message
                    else:
                        self._note(message['method'], message.get('params', {}))
                    self._arrived.notify_all()
        except (OSError, ValueError):
            with self._arrived:
                self._gone = True
                self._arrived.notify_all()

    def _note(self, event: str, params: dict) -> None:
        if event == 'Page.frameNavigated' and 'parentId' not in params['frame']:
            frame = params['frame']
            url = frame.get('unreachableUrl') or frame['url']
            page = unquote(urlsplit(url).path)
            if page.startswith(BASE_PATH):
                page = page[len(BASE_PATH):]
            self.opened.append(OpenedPage(page, failed='unreachableUrl' in frame))
            self._journal.add('browser', f'moved to {url}{" (error page)" if self.opened[-1].failed else ""}')
        elif event == 'Page.loadEventFired':
            if self.opened:
                self.opened[-1].loaded = True
            self._journal.add('browser', 'page loaded')
        elif event == 'Runtime.consoleAPICalled':
            text = ' '.join(str(arg.get('value', arg.get('description', ''))) for arg in params['args'])
            self._journal.add('console', f'{params["type"]}: {text}')
        elif event == 'Runtime.exceptionThrown':
            details = params['exceptionDetails']
            error = details.get('exception', {}).get('description') or details.get('text')
            self._journal.add('console', f'uncaught: {error}')
        elif event == 'Log.entryAdded':
            entry = params['entry']
            self._journal.add('console', f'{entry["level"]}: {entry["text"]} {entry.get("url", "")}')
        elif event == 'ServiceWorker.workerVersionUpdated':
            for version in params['versions']:
                number, state = version['versionId'], f'{version["status"]}, {version["runningStatus"]}'
                # Chrome also reports workers of its own, and repeats itself.
                if version['scriptURL'].startswith(self._origin) and self._last_states.get(number) != state:
                    self._last_states[number] = state
                    self._journal.add('worker', f'version {number}: {state}')
        elif event == 'ServiceWorker.workerErrorReported':
            self._journal.add('worker', f'error: {params["errorMessage"].get("errorMessage")}')
        elif event == 'Inspector.targetCrashed':
            self._journal.add('browser', 'THE PAGE CRASHED')

    def command(self, method: str, timeout: float = STEP_TIMEOUT, **params: Any) -> dict:
        with self._arrived:
            self._last_id += 1
            number = self._last_id
        try:
            self._devtools.send(json.dumps({'id': number, 'method': method, 'params': params}).encode())
        except OSError as err:
            raise RuntimeError(f'Lost the browser: {err}') from err
        with self._arrived:
            self._arrived.wait_for(lambda: number in self._answers or self._gone, timeout)
            answer = self._answers.pop(number, None)
        if answer is None:
            if self._gone:
                raise RuntimeError(f'Lost the browser during {method}')
            raise PageBusy(f'no answer to {method} in {timeout:.0f} s')
        if 'error' in answer:
            raise PageBusy(f'{method}: {answer["error"].get("message")}')
        return answer['result']

    def run(self, script: str, timeout: float = STEP_TIMEOUT) -> Any:
        """Runs a JavaScript expression in the page and returns its value, awaited if it is a promise."""
        answer = self.command('Runtime.evaluate', timeout, expression=script, awaitPromise=True, returnByValue=True)
        if 'exceptionDetails' in answer:
            details = answer['exceptionDetails']
            raise CheckFailed(f'The script failed in the page: '
                              f'{details.get("exception", {}).get("description") or details.get("text")}\n{script}')
        return answer['result'].get('value')

    # --- What a reader does ---

    def go(self, reference: str) -> None:
        """Opens a page as if its address was typed in."""
        self._journal.add('check', f'typing the address of {reference or "the home page"}')
        self.command('Page.navigate', url=f'{self._origin}{BASE_PATH}{reference}')

    @staticmethod
    def tap_script(reference: str) -> str:
        """JavaScript that taps a link to a page, given as the worker's manifest spells it."""
        return ('(() => { const link = document.createElement("a"); '
                f'link.href = {json.dumps(BASE_PATH + reference)}; document.body.append(link); link.click(); }})()')

    def tap(self, reference: str) -> None:
        self._journal.add('check', f'tapping a link to {reference}')
        self.run(self.tap_script(reference))

    # --- What came of it ---

    def worker_states(self) -> dict:
        return self.run('''navigator.serviceWorker.getRegistration().then((r) => ({
            installing: r && r.installing ? r.installing.state : null,
            waiting: r && r.waiting ? r.waiting.state : null,
            active: r && r.active ? r.active.state : null,
            controlled: !!navigator.serviceWorker.controller,
        }))''', timeout=5)

    def _kill(self) -> None:
        if self._process:
            if os.name == 'posix':
                try:
                    os.killpg(self._process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:
                subprocess.run(['taskkill', '/PID', str(self._process.pid), '/T', '/F'], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, check=False)
            self._process.wait(STEP_TIMEOUT)

    def close(self) -> None:
        """Stops the browser and removes its profile. Trouble with that is printed, not raised."""
        if self._devtools:
            self._devtools.close()
        try:
            self._kill()
        except (OSError, subprocess.SubprocessError) as err:
            print(f'Could not stop the browser: {err}', file=sys.stderr)

        # Windows lets go of a killed process's files a moment later.
        for _ in range(100):
            shutil.rmtree(self._profile, ignore_errors=True)
            if not self._profile.exists():
                return
            time.sleep(0.1)
        print(f'Could not remove the temporary browser profile {self._profile}', file=sys.stderr)


# --- Checks ---

class Session:
    """
    A server and a browser looking at it. Use as a context manager: if the block fails,
    everything needed to see why is printed.
    """

    def __init__(self, executable: str, files: Dict[str, bytes]) -> None:
        self.journal = Journal()
        self.server = SiteServer(files, self.journal)
        try:
            self.browser = Browser(executable, self.server.origin, self.journal)
        except Exception as err:
            err.evidence = ('', self.journal.tail())
            print(without_commands(self.journal.tail()))
            self.server.go_down()
            raise

    def __enter__(self) -> 'Session':
        return self

    def __exit__(self, kind: Any, error: Any, trace: Any) -> None:
        try:
            if isinstance(error, Exception) and not isinstance(error, NewWorkerLeftWaiting):
                self._report(error)
        finally:
            try:
                self.browser.close()
            finally:
                self.server.go_down()

    def _report(self, error: Exception) -> None:
        """Prints what happened, and leaves the core of it on the error for an annotation."""
        try:
            states = self.browser.worker_states()
        except Exception as err:  # Whatever is wrong, the rest of the report still matters.
            states = f'unknown ({err!r})'
        now = (f'worker states now:   {states}\n'
               f'requests unanswered: {[request.page for request in self.server.unanswered()]}\n'
               f'tab history:         {[page.page for page in self.browser.opened]}')
        error.evidence = (now, self.journal.tail())
        print('--- service worker check failed: what happened ---')
        print(without_commands(f'{self.journal.tail()}\n{now}\nbrowser output:\n{self.browser.output()}'))
        print('--- end ---', flush=True)

    def wait_until(self, what: str, ready: Callable[[], Any], timeout: float = STEP_TIMEOUT) -> Any:
        """Polls until `ready` returns something true, and returns that."""
        deadline = time.monotonic() + timeout
        while True:
            try:
                result = ready()
            except PageBusy:
                result = None
            if result:
                return result
            if time.monotonic() > deadline:
                raise CheckFailed(f'Gave up after {timeout:.0f} s waiting for {what}')
            time.sleep(0.03)

    def wait_opened(self, reference: str, since: int, timeout: float = STEP_TIMEOUT) -> str:
        """
        Waits for the tab to move and checks that it moved to the right page.

        :param reference: the page expected, as the worker's manifest spells it
        :param since: length of `browser.opened` before the action that opens it
        :param timeout: seconds to wait
        :return: the text of the opened page
        """
        self.wait_until(f'the tab to open {reference or "the home page"}',
                        lambda: self.browser.opened[since:], timeout)
        opened = self.browser.opened[since]
        if opened.failed or opened.page != unquote(reference):
            raise CheckFailed(f'Expected the tab to open {unquote(reference)!r}, but it went to {opened}')
        self.wait_until(f'{reference or "the home page"} to finish loading', lambda: opened.loaded, timeout)
        return self.wait_until('the text of the page', lambda: self.browser.run('document.body.innerText'), timeout)

    def visit(self, reference: str) -> str:
        since = len(self.browser.opened)
        self.browser.tap(reference)
        return self.wait_opened(reference, since)

    def wait_controlled(self) -> None:
        """Waits for the first worker to be active and in charge of the open page."""
        expected = {'installing': None, 'waiting': None, 'active': 'activated', 'controlled': True}
        self.wait_until('the service worker to activate and take over the page',
                        lambda: self.browser.worker_states() == expected)

    def unsaved_pages(self) -> List[str]:
        """The manifest pages whose saved copy is missing, or is not what the server has now."""
        manifest = read_manifest(self.server.files)
        missing = self.browser.run('''(async (pages) => {
            const found = await Promise.all(pages.map((page) => caches.match(new URL(page, location.origin + %s))));
            return pages.filter((page, i) => !found[i]);
        })(%s)''' % (json.dumps(BASE_PATH), json.dumps(manifest)))
        if missing:
            return missing
        expected = {page: hashlib.sha256(self.server.files[unquote(page)]).hexdigest() for page in manifest}
        return self.browser.run('''(async (pages) => {
            const wrong = [];
            for (const [page, expected] of Object.entries(pages)) {
                const saved = await caches.match(new URL(page, location.origin + %s));
                const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', await saved.arrayBuffer()));
                if ([...digest].map((byte) => byte.toString(16).padStart(2, '0')).join('') !== expected) {
                    wrong.push(page);
                }
            }
            return wrong;
        })(%s)''' % (json.dumps(BASE_PATH), json.dumps(expected)))

    def wait_warm(self, timeout: float = STEP_TIMEOUT) -> None:
        """Waits until the current build of every page in the manifest is saved for offline use."""
        unsaved: List[str] = ['(never found out)']

        def done() -> bool:
            unsaved[:] = self.unsaved_pages()
            return not unsaved

        try:
            self.wait_until('the warm to save every page', done, timeout)
        except CheckFailed as err:
            raise CheckFailed(f'{err}; {len(unsaved)} not saved, such as {unsaved[:5]}') from None

    def new_build_lands(self, files: Dict[str, bytes]) -> None:
        """Deploys a build and has the open page look for one, as it does when it regains focus."""
        self.server.publish(files)
        self.browser.run('window.dispatchEvent(new Event("focus"))')

    def wait_new_build_opened(self, reference: str, since: int) -> str:
        """
        Like `wait_opened`, for a page that opens because a new worker took over.

        :raises NewWorkerLeftWaiting: if Chrome is seen to sit on the new worker
        """
        waiting_since: List[float] = []

        def moved() -> bool:
            if self.browser.opened[since:]:
                return True
            states = self.browser.worker_states()
            # A worker with requests in progress is rightly waited for. That is not this.
            if states['waiting'] == 'installed' and states['active'] == 'activated' and not self.server.unanswered():
                waiting_since.append(time.monotonic())
                if waiting_since[-1] - waiting_since[0] > LEFT_WAITING_AFTER:
                    raise NewWorkerLeftWaiting(f'worker states {states}, no request in progress, '
                                               f'for {LEFT_WAITING_AFTER:.0f} s')
            else:
                waiting_since.clear()
            return False

        self.wait_until(f'the new build to open {reference}', moved)
        return self.wait_opened(reference, since)


# --- The finished build ---

def load_site(site_dir: Path) -> Dict[str, bytes]:
    """Reads a built site into memory, keyed by site-relative path."""
    return {path.relative_to(site_dir).as_posix(): path.read_bytes() for path in site_dir.rglob('*') if path.is_file()}


def read_manifest(files: Dict[str, bytes]) -> List[str]:
    """The pages the site's service worker promises to save, as URL references."""
    match = re.search(r'^const PAGES = (\[.*\]);\s*$', files['sw.js'].decode('utf-8'), re.MULTILINE)
    if not match:
        raise CheckFailed('No page manifest found in sw.js')
    return json.loads(match.group(1))


def page_title(source: bytes) -> str:
    """A page's title as the browser reports it."""
    match = re.search(r'<title[^>]*>(.*?)</title>', source.decode('utf-8'), re.DOTALL | re.IGNORECASE)
    # Browsers collapse ASCII whitespace only, so a non-breaking space stays as it is.
    return re.sub(r'[ \t\n\f\r]+', ' ', html.unescape(match.group(1))).strip(' ') if match else ''


def pick_offline_pages(files: Dict[str, bytes], manifest: List[str]) -> List[str]:
    """A recipe and, if there is one, a page whose name needs care in a URL."""
    recipes = [page for page in manifest if page.startswith('recipes/') and not page.endswith('/index.html')]
    awkward = [page for page in manifest if not re.fullmatch(r'[\w/.-]+', page, re.ASCII)]
    return list(dict.fromkeys(recipes[-1:] + awkward[-1:]))


def check_built_site(site_dir: Path, executable: str) -> None:
    """
    Checks the offline behaviour of a finished build in a real browser.

    :param site_dir: root of the built site, with its generated `sw.js`
    :param executable: the Chrome to run
    :raises CheckFailed: if the site does not work as it should
    """
    files = load_site(site_dir)
    manifest = read_manifest(files)
    offline_pages = pick_offline_pages(files, manifest)
    if not offline_pages:
        raise CheckFailed('The build has no recipe page to open offline')

    with Session(executable, files) as session:
        session.browser.go('')
        session.wait_opened('', since=0)
        session.wait_controlled()
        print('The service worker activated and took over the page.')

        session.wait_warm(timeout=180)
        print(f'The warm saved all {len(manifest)} pages.')

        session.server.go_down()
        for page in offline_pages:
            session.visit(page)
            title = session.browser.run('document.title')
            expected = page_title(files[unquote(page)])
            if title != expected:
                raise CheckFailed(f'With the server down, {page} opened as {title!r} instead of {expected!r}')
            print(without_commands(f'Opened with the server down, never visited before: {page}'))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--site-dir', type=Path, default=DEFAULT_SITE_DIR,
                        help='root of the built Jekyll site (default: %(default)s)')
    args = parser.parse_args()

    try:
        if not (args.site_dir / 'sw.js').is_file():
            raise CheckFailed(f'No sw.js in {args.site_dir} (run scripts/build_sw.py first)')
        executable = find_chrome()
        if not executable:
            raise CheckFailed(f'No Chrome found (set {CHROME_VARIABLE})')
        print(f'--- Checking the built site in {executable} ---', flush=True)
        check_built_site(args.site_dir, executable)
    except Exception as err:
        annotate('error', 'Built site browser check', f'{type(err).__name__}: {err}',
                 *getattr(err, 'evidence', ()))
        if not isinstance(err, CheckFailed):
            print(without_commands(traceback.format_exc()), file=sys.stderr)
        sys.exit(without_commands(f'FAIL: {err}'))
    print('The built site works offline.')


if __name__ == '__main__':
    main()
