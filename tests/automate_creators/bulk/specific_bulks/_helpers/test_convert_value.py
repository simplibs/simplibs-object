import pytest

from simplibs.object.automate_creators.bulk.specific_bulks._helpers import convert_value
from simplibs.sentinels import UNSET


@pytest.mark.parametrize("raw", [None, "", "   "], ids=["none", "empty", "spaces"])
@pytest.mark.parametrize("value_type", [UNSET, int, str, bool, float])
def test_an_empty_cell_has_no_default_whatever_the_type(raw, value_type) -> None:
    assert convert_value(raw, value_type) is UNSET


# The type of the row decides how the text is read.
@pytest.mark.parametrize(
    ("raw", "value_type", "expected"),
    [
        (" 12 ", str, "12"),
        ("abc", str, "abc"),
        ("12", int, 12),
        ("-3", int, -3),
        ("2.5", float, 2.5),
        ("7", float, 7.0),
        ("true", bool, True),
        ("TRUE", bool, True),
        ("yes", bool, True),
        ("1", bool, True),
        ("false", bool, False),
        ("no", bool, False),
        ("0", bool, False),
    ],
)
def test_a_cell_is_read_as_the_type_of_the_row(raw, value_type, expected) -> None:
    result = convert_value(raw, value_type)

    assert result == expected
    assert type(result) is type(expected)


# What cannot be read stays text, and the creator reports it.
@pytest.mark.parametrize(
    ("raw", "value_type"),
    [("abc", int), ("1.5", int), ("abc", float), ("maybe", bool), ("2", bool)],
)
def test_a_cell_that_does_not_fit_the_type_stays_text(raw, value_type) -> None:
    assert convert_value(raw, value_type) == raw


# No type: the first type that accepts the text.
@pytest.mark.parametrize(
    ("raw", "expected"),
    [("12", 12), ("-3", -3), ("2.5", 2.5), ("1e3", 1000.0), ("abc", "abc"), ("true", "true"), (" 7 ", 7)],
)
def test_without_a_type_the_text_becomes_a_number_when_it_can(raw, expected) -> None:
    result = convert_value(raw)

    assert result == expected
    assert type(result) is type(expected)
