"""Tests for the GitHub Actions annotations in `scripts/annotations.py`."""

from scripts.annotations import MAX_ANNOTATION_BYTES
from scripts.annotations import annotate
from scripts.annotations import format_annotation
from scripts.annotations import without_commands


def test_line_breaks_and_percent_signs_are_escaped():
    line = format_annotation('error', 'a::b, c', '100%\r\nbad')
    assert line == '::error title=a%3A%3Ab%2C c::100%25%0D%0Abad'


def test_the_problem_the_state_and_the_end_of_the_log_survive_shortening():
    line = format_annotation('error', 't', 'PROBLEM ' + 'é' * 5000, 'STATE ' + 's' * 5000, 'x' * 5000 + ' LAST')
    details = line.split('::', 2)[2]
    assert details.startswith('PROBLEM')
    assert '%0ASTATE' in details
    assert details.endswith(' LAST')
    assert len(details.replace('%0A', '\n').encode('utf-8')) <= MAX_ANNOTATION_BYTES


def test_text_from_a_page_cannot_give_the_runner_commands():
    text = 'fine :: 1\n::error::a\r \t::set-env::b\r\n\u2003::c\nx ###[command]d\x0b::e'
    safe = without_commands(text)
    assert safe.split('\n') == ['fine :: 1', '| ::error::a', '|  \t::set-env::b', '| \u2003::c', 'x ### [command]d',
                                '| ::e']


def test_nothing_is_printed_outside_github_actions(monkeypatch, capsys):
    monkeypatch.delenv('GITHUB_ACTIONS', raising=False)
    annotate('error', 't', 'problem')
    assert capsys.readouterr().out == ''

    monkeypatch.setenv('GITHUB_ACTIONS', 'true')
    annotate('error', 't', 'problem')
    assert capsys.readouterr().out == '\n::error title=t::problem\n'
