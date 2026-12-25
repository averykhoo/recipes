"""
Reports problems as GitHub Actions annotations.

Reading a job's log through the API needs a token, but its annotations are public. So in
Actions a failure is also printed as a workflow command, which GitHub turns into one.
Outside Actions nothing is printed.
"""

import os

# GitHub cuts long annotations off, and shows about ten errors per step.
MAX_ANNOTATION_BYTES = 3000
MAX_ANNOTATIONS_PER_STEP = 10


def in_github_actions() -> bool:
    return os.environ.get('GITHUB_ACTIONS') == 'true'


def shorten(text: str, limit: int, keep_end: bool = False) -> str:
    """Cuts text to a number of UTF-8 bytes, marking the cut."""
    data = text.encode('utf-8', errors='replace')
    if len(data) <= limit:
        return data.decode('utf-8')
    room = max(0, limit - len('[...]'))
    if keep_end:
        return '[...]' + data[len(data) - room:].decode('utf-8', errors='ignore')
    return data[:room].decode('utf-8', errors='ignore') + '[...]'


def without_commands(text: str) -> str:
    """
    Makes text from a page or a browser safe to print in a job's log.

    The runner obeys a line that starts with '::', also after whitespace, and '##['
    anywhere in a line. Such text is changed just enough that it no longer does.
    """
    lines = text.replace('##[', '## [').splitlines()
    return '\n'.join(f'| {line}' if line.lstrip().startswith('::') else line for line in lines)


def format_annotation(level: str, title: str, problem: str, state: str = '', log: str = '') -> str:
    """
    Builds the workflow command for one annotation.

    :param level: 'error' or 'warning'
    :param title: the name of the test or check
    :param problem: what went wrong; comes first
    :param state: how things stood when it went wrong; comes second
    :param log: fills the space left; its end matters most
    :return: the command, to be printed on a line of its own
    """
    details = shorten(problem, MAX_ANNOTATION_BYTES // 2 if state or log else MAX_ANNOTATION_BYTES)
    if state:
        details += '\n' + shorten(state, MAX_ANNOTATION_BYTES // 5)
    if log:
        details += '\n' + shorten(log, MAX_ANNOTATION_BYTES - len(details.encode('utf-8')) - 1, keep_end=True)

    def escape(text: str) -> str:
        return text.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')

    return f'::{level} title={escape(title).replace(":", "%3A").replace(",", "%2C")}::{escape(details)}'


def annotate(level: str, title: str, problem: str, state: str = '', log: str = '') -> None:
    """Prints an annotation, if this is running in GitHub Actions."""
    if in_github_actions():
        print(f'\n{format_annotation(level, title, problem, state, log)}', flush=True)
