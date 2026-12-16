import pytest

from simplibs.object.automate_creators.bulk.specific_bulks._helpers import get_row_item
from simplibs.sentinels import UNSET


@pytest.mark.parametrize("row", [["a", "b", "c"], ("a", "b", "c")], ids=["list", "tuple"])
def test_it_gives_the_item_at_the_index(row) -> None:
    assert get_row_item(row, 0) == "a"
    assert get_row_item(row, 2) == "c"


def test_a_short_row_gives_unset_by_default() -> None:
    assert get_row_item(["a"], 1) is UNSET


def test_a_short_row_gives_the_default_that_was_asked() -> None:
    assert get_row_item(["a"], 3, False) is False


def test_an_item_that_is_none_is_given_as_it_is() -> None:
    assert get_row_item([None], 0, "fallback") is None


def test_the_last_index_is_the_edge() -> None:
    assert get_row_item(["a", "b"], 1) == "b"
    assert get_row_item(["a", "b"], 2) is UNSET
