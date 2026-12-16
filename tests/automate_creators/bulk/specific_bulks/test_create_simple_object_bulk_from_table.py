import pytest

from simplibs.base.exceptions import SimpleDefinitionError, SimpleRuntimeError
from simplibs.object.automate_creators.bulk.specific_bulks import create_simple_object_bulk_from_table
from simplibs.sentinels import UNSET


def test_every_row_gives_its_class_in_order() -> None:
    result = create_simple_object_bulk_from_table([["Width", 2], ["Name", "x"]])

    assert [item.__name__ for item in result] == ["Width", "Name"]
    assert [item().value for item in result] == [2, "x"]


@pytest.mark.parametrize("make", [list, tuple], ids=["list", "tuple"])
def test_the_table_and_its_rows_may_be_lists_or_tuples(make) -> None:
    result = create_simple_object_bulk_from_table(make([make(["Width", 2]), make(["Height", 3])]))

    assert [item().value for item in result] == [2, 3]


def test_the_columns_are_the_name_the_default_the_type_and_the_rule() -> None:
    (width,) = create_simple_object_bulk_from_table([["Width", 2, int, lambda value: value >= 0]])

    assert width.meta.value_type is int
    assert width.validate(5, return_bool=True) is True
    assert width.validate(-1, return_bool=True) is False


def test_the_type_column_may_be_a_union() -> None:
    (ratio,) = create_simple_object_bulk_from_table([["Ratio", 2, int | float]])

    assert ratio.meta.value_type == int | float


def test_the_seventh_column_asks_for_an_instance() -> None:
    (result,) = create_simple_object_bulk_from_table([["Width", 2, UNSET, UNSET, UNSET, UNSET, True]])

    assert result.value == 2


def test_a_short_row_means_the_columns_that_are_missing_are_unset_and_a_class_is_made() -> None:
    (result,) = create_simple_object_bulk_from_table([["Width", 2]])

    assert isinstance(result, type)


def test_no_row_gives_nothing() -> None:
    assert create_simple_object_bulk_from_table([]) == []


@pytest.mark.parametrize("bad", ["text", 5, None, {"a": 1}], ids=["text", "number", "none", "dict"])
def test_a_table_that_is_not_a_list_or_a_tuple_is_refused(bad) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        create_simple_object_bulk_from_table(bad)

    assert caught.value.error_name == "OBJECT_BULK_INPUT_NOT_SEQUENCE_ERROR"


@pytest.mark.parametrize(("bad", "index"), [("text", 0), (5, 1), (None, 2), ({"a": 1}, 1)])
def test_a_row_that_is_not_a_list_or_a_tuple_is_refused_with_its_place(bad, index) -> None:
    rows = [["A", 1], ["B", 2], ["C", 3]]
    rows[index] = bad

    with pytest.raises(SimpleRuntimeError) as caught:
        create_simple_object_bulk_from_table(rows)

    assert caught.value.error_name == "OBJECT_BULK_TABLE_ROW_NOT_SEQUENCE_ERROR"
    assert f"index {index}" in caught.value.problem


def test_an_empty_row_is_refused_as_a_case_without_a_name() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_simple_object_bulk_from_table([[]])

    assert caught.value.error_name == "CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR"


def test_a_row_that_gives_a_logic_to_a_constant_is_refused() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_simple_object_bulk_from_table([["Width", 2, UNSET, UNSET, lambda: 1]])

    assert caught.value.error_name == "OBJECT_CREATOR_CONSTANT_HAS_NOT_LOGIC_ERROR"
