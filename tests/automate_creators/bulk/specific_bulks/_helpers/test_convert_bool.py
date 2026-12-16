import pytest

from simplibs.object.automate_creators.bulk.specific_bulks._helpers import convert_bool


@pytest.mark.parametrize("raw", ["true", "TRUE", "True", " yes ", "YES", "1", "  1  "])
def test_the_words_of_yes_are_true(raw) -> None:
    assert convert_bool(raw) is True


@pytest.mark.parametrize("raw", ["false", "FALSE", "0", "no", "maybe", "2", "y", "on"])
def test_every_other_word_is_false(raw) -> None:
    assert convert_bool(raw) is False


@pytest.mark.parametrize("raw", ["false", "no", "maybe"])
def test_a_word_beats_the_default(raw) -> None:
    assert convert_bool(raw, default=True) is False
    assert convert_bool("yes", default=False) is True


@pytest.mark.parametrize("raw", [None, "", "  "])
@pytest.mark.parametrize("default", [True, False])
def test_a_missing_column_and_an_empty_cell_give_the_default(raw, default) -> None:
    assert convert_bool(raw, default=default) is default


def test_without_a_default_a_missing_cell_is_false() -> None:
    assert convert_bool(None) is False
    assert convert_bool("") is False
