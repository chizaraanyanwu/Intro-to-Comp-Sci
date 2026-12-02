"""CSCA08 Assignment 3: arxiv.org

A simple checker for functions in arxiv_functions.py.

This code is provided solely for the personal and private use of
students taking the CSCA08 course at the University of
Toronto. Copying for purposes other than this use is expressly
prohibited. All forms of distribution of this code, whether as given
or with any changes, are expressly prohibited.

All of the files in this directory and all subdirectories are:
Copyright (c) 2021-2023 Anya Tafliovich.

"""

import os
import sys
from io import StringIO
from typing import Any

PYTA_LOCATION = './pyta'

# pytest is bundled with PyTA in PYTA_LOCATION.
sys.path.insert(0, PYTA_LOCATION)

import pytest  # noqa: E402

import arxiv_functions as arxiv  # noqa: E402
import checker  # noqa: E402

MODULENAME = 'arxiv_functions'
STUDENT_TESTS = 'test_get_most_published_authors.py'
PYTA_CONFIG = 'a3_pyta.txt'
TARGET_LEN = 79
SEP = '='

CONSTANTS = {
    'ID': 'identifier',
    'TITLE': 'title',
    'CREATED': 'created',
    'MODIFIED': 'modified',
    'AUTHORS': 'authors',
    'ABSTRACT': 'abstract',
    'END': 'END'
}

DATA_FILE = """008
Intro to CS is the best course ever
2021-09-01

Ponce,Marcelo
Tafliovich,Anya Y.

We present clear evidence that Introduction to
Computer Science is the best course.
END
827
University of Toronto is the best university
2021-08-20
2021-10-02
Ponce,Marcelo
Bretscher,Anna
Tafliovich,Anya Y.

We show a formal proof that the University of
Toronto is the best university.
END
"""

# An article with no title, dates, authors or abstract.
MISSING_INFO_FILE = """042




END
"""

DATA_DICT = {
    '008': {
        'identifier': '008',
        'title': 'Intro to CS is the best course ever',
        'created': '2021-09-01',
        'modified': None,
        'authors': [('Ponce', 'Marcelo'), ('Tafliovich', 'Anya Y.')],
        'abstract': '''We present clear evidence that Introduction to
Computer Science is the best course.'''},
    '827': {
        'identifier': '827',
        'title': 'University of Toronto is the best university',
        'created': '2021-08-20',
        'modified': '2021-10-02',
        'authors': [('Bretscher', 'Anna'),
                    ('Ponce', 'Marcelo'),
                    ('Tafliovich', 'Anya Y.')],
        'abstract': '''We show a formal proof that the University of
Toronto is the best university.'''}
}


# A simple checker (NOT a full tester!) for assignment functions.

def test_read_arxiv_file() -> None:
    """A simple check for read_arxiv_file."""

    result = checker.returns_dict_of(
        arxiv.read_arxiv_file, [StringIO(DATA_FILE)], str, dict)
    assert result[0], result[1]

    valid_keys = {'identifier', 'title', 'created', 'modified',
                  'authors', 'abstract'}
    msg = 'Value corresponding to key "{}" should be a {}.'
    for article in result[1].values():
        assert (isinstance(article['authors'], list)
                and _all_names(article['authors'])), \
            msg.format('authors', 'list of names')
        for key in valid_keys - {'authors'}:
            assert article[key] is None or isinstance(article[key], str), \
                msg.format(key, 'str or None')


def test_read_arxiv_file_missing_info() -> None:
    """Check that read_arxiv_file stores missing information, including
    an abstract of zero lines, as None (and missing authors as [])."""

    result = arxiv.read_arxiv_file(StringIO(MISSING_INFO_FILE))
    assert isinstance(result, dict) and '042' in result, \
        'read_arxiv_file should return a dict with the key "042".'
    article = result['042']
    assert article['authors'] == [], \
        'Value corresponding to key "authors" should be [] if there are ' \
        'no authors, but is {}.'.format(repr(article['authors']))
    for key in ['title', 'created', 'modified', 'abstract']:
        assert article[key] is None, \
            'Value corresponding to key "{}" should be None if that ' \
            'information is not provided, but is {}.'.format(
                key, repr(article[key]))


def test_make_author_to_articles() -> None:
    """A simple check for make_author_to_articles."""

    result = checker.type_check_simple(
        arxiv.make_author_to_articles, [DATA_DICT], dict)
    assert result[0], result[1]

    msg = ('make_author_to_articles should return a dict in which\n'
           'keys are names (Tuple[str, str]) and values are lists of\n'
           'article IDs (List[str]).')
    for key, value in result[1].items():
        assert (_is_name(key) and isinstance(value, list)
                and all(isinstance(elt, str) for elt in value)), msg


def test_get_coauthors() -> None:
    """A simple check for get_coauthors."""

    _check_list_of_names(arxiv.get_coauthors,
                         [DATA_DICT, ('Tafliovich', 'Anya Y.')])


def test_get_most_published_authors() -> None:
    """A simple check for get_most_published_authors."""

    _check_list_of_names(arxiv.get_most_published_authors, [DATA_DICT])


def test_suggest_collaborators() -> None:
    """A simple check for suggest_collaborators."""

    _check_list_of_names(arxiv.suggest_collaborators,
                         [DATA_DICT, ('Tafliovich', 'Anya Y.')])


def test_has_prolific_authors() -> None:
    """A simple check for has_prolific_authors."""

    by_author = {
        ('Ponce', 'Marcelo'): ['008', '827'],
        ('Tafliovich', 'Anya Y.'): ['008', '827'],
        ('Bretscher', 'Anna'): ['827']
    }
    _check_simple_type(arxiv.has_prolific_authors,
                       [by_author, DATA_DICT['008'], 2], bool)


def test_keep_prolific_authors() -> None:
    """A simple check for keep_prolific_authors: only checks that the
    return value is None."""

    _check_simple_type(arxiv.keep_prolific_authors, [DATA_DICT, 2],
                       type(None))


@pytest.mark.parametrize('name, expected', CONSTANTS.items())
def test_constants(name: str, expected: str) -> None:
    """Check that the value of constant name has not been changed."""

    actual = getattr(arxiv, name)
    assert actual == expected, \
        f'The value of {name} should be {expected} but is {actual}.'


def _check_list_of_names(func: callable, args: list) -> None:
    """Check that func called with arguments args returns a
    list[constants.NameType].

    """

    result = checker.type_check_simple(func, args, list)
    assert result[0], result[1]

    msg = (f'{func.__name__} should return a list of tuples of two strs:\n'
           '[(lastname1, firstname1), (lastname2, firstname2), ...]\n'
           'Test your function thoroughly!')
    assert _all_names(result[1]), msg


def _check_simple_type(func: callable, args: list, expected: type) -> None:
    """Check that func called with arguments args returns a value of type
    expected.

    """

    result = checker.type_check_simple(func, args, expected)
    assert result[0], result[1]


def _all_names(obj: Any) -> bool:
    """Return whether every item in obj is of type constants.NameType."""

    return all(_is_name(name) for name in obj)


def _is_name(obj: Any) -> bool:
    """Return whether obj is a name, i.e. a tuple[str, str]."""

    return (isinstance(obj, tuple) and len(obj) == 2 and
            isinstance(obj[0], str) and isinstance(obj[1], str))


if __name__ == '__main__':
    checker.ensure_no_io(MODULENAME)

    print(''.center(TARGET_LEN, SEP))
    print(' Start: checking coding style '.center(TARGET_LEN, SEP))
    checker.run_pyta(MODULENAME + '.py', PYTA_LOCATION, PYTA_CONFIG)
    print(' End checking coding style '.center(TARGET_LEN, SEP))

    print(' Start: checking type contracts '.center(TARGET_LEN, SEP))
    pytest.main(['-v', '-p', 'no:cacheprovider', __file__])
    print(' End checking type contracts '.center(TARGET_LEN, SEP))

    print(' Start: running your tests '.center(TARGET_LEN, SEP))
    if os.path.exists(STUDENT_TESTS):
        pytest.main(['-v', '-p', 'no:cacheprovider', STUDENT_TESTS])
    else:
        print(f'Could not find {STUDENT_TESTS} in this folder.')
    print(' End running your tests '.center(TARGET_LEN, SEP))

    print('\nScroll up to see ALL RESULTS:')
    print('  - checking coding style')
    print('  - checking type contract')
    print(f'  - running your tests in {STUDENT_TESTS}')
    print('    (passing them does not mean they are complete!)\n')
