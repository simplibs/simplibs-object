import pytest

from simplibs.object._constants import COMPOSITE_RESERVED_NAMES, INNER_FORBIDDEN_NAMES

# The keywords of Python, written out by hand (the same in 3.11 to 3.14).
KEYWORDS = {
    "False", "None", "True", "and", "as", "assert", "async", "await", "break", "class", "continue", "def", "del",
    "elif", "else", "except", "finally", "for", "from", "global", "if", "import", "in", "is", "lambda", "nonlocal",
    "not", "or", "pass", "raise", "return", "try", "while", "with", "yield",
}


def test_it_is_an_immutable_set() -> None:
    assert type(INNER_FORBIDDEN_NAMES) is frozenset


def test_it_adds_init_mixins_cls_and_the_keywords_to_the_reserved_names_of_a_composite() -> None:
    assert INNER_FORBIDDEN_NAMES - COMPOSITE_RESERVED_NAMES == KEYWORDS | {"init_mixins", "cls"}


def test_cls_is_forbidden_for_an_inner_but_it_is_not_an_attribute_that_a_mixin_may_not_define() -> None:
    assert "cls" in INNER_FORBIDDEN_NAMES
    assert "cls" not in COMPOSITE_RESERVED_NAMES


def test_init_mixins_is_not_reserved_for_a_mixin() -> None:
    assert "init_mixins" not in COMPOSITE_RESERVED_NAMES


@pytest.mark.parametrize("name", ["from", "class", "None", "lambda"])
def test_a_keyword_is_forbidden(name: str) -> None:
    assert name in INNER_FORBIDDEN_NAMES


def test_the_capitalised_spelling_of_a_keyword_is_allowed() -> None:
    assert "From" not in INNER_FORBIDDEN_NAMES
    assert "Class" not in INNER_FORBIDDEN_NAMES
