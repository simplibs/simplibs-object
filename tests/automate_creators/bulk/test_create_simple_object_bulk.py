import pytest

from simplibs.base.exceptions import SimpleDefinitionError, SimpleRuntimeError
from simplibs.object.automate_creators.bulk import BulkCase, create_simple_object_bulk


def refused(call) -> str:
    with pytest.raises(SimpleRuntimeError) as caught:
        call()
    return caught.value.error_name


def names(result) -> list[str]:
    return [item.__name__ for item in result]


# A sequence: the first item decides.
@pytest.mark.parametrize("empty", [[], ()], ids=["list", "tuple"])
def test_an_empty_sequence_creates_nothing(empty) -> None:
    assert create_simple_object_bulk(empty) == []


@pytest.mark.parametrize("make", [list, tuple], ids=["list", "tuple"])
def test_cases_are_created_in_order(make) -> None:
    result = create_simple_object_bulk(make([BulkCase("Width", default=2), BulkCase("Name", default="x")]))

    assert names(result) == ["Width", "Name"]
    assert [item().value for item in result] == [2, "x"]


def test_dicts_are_created_in_order() -> None:
    result = create_simple_object_bulk([{"class_name": "Width", "default": 2}, {"class_name": "Name", "default": "x"}])

    assert names(result) == ["Width", "Name"]


def test_rows_of_a_table_are_created_in_order() -> None:
    result = create_simple_object_bulk([["Width", 2], ["Name", "x"]])

    assert names(result) == ["Width", "Name"]


def test_rows_may_be_tuples() -> None:
    assert names(create_simple_object_bulk([("Width", 2), ("Name", "x")])) == ["Width", "Name"]


@pytest.mark.parametrize("first", [5, "text", None, 1.5, {1}], ids=["number", "text", "none", "float", "set"])
def test_a_first_item_of_no_known_form_is_refused(first) -> None:
    assert refused(lambda: create_simple_object_bulk([first, {"class_name": "A", "default": 1}])) == "OBJECT_BULK_UNRECOGNIZED_ITEM_ERROR"


def test_the_items_after_the_first_are_not_looked_at_by_the_orchestrator() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        create_simple_object_bulk([BulkCase("A", default=1), {"class_name": "B", "default": 2}])

    assert caught.value.error_name == "OBJECT_BULK_ITEM_IS_NOT_BULK_DICT_ERROR"


# A string: the start of the text decides.
def test_a_text_that_starts_with_a_bracket_is_json() -> None:
    assert names(create_simple_object_bulk('[{"class_name": "Width", "default": 2}]')) == ["Width"]


def test_the_bracket_may_come_after_white_space() -> None:
    assert names(create_simple_object_bulk('  \n\t[{"class_name": "Width", "default": 2}]')) == ["Width"]


def test_a_text_that_starts_with_a_bracket_but_is_not_json_is_a_json_error() -> None:
    assert refused(lambda: create_simple_object_bulk("[class_name: A]")) == "OBJECT_BULK_DECODE_FAILED_ERROR"


@pytest.mark.parametrize("separator", [",", ";"])
def test_a_text_whose_first_line_has_class_name_and_a_separator_is_csv(separator) -> None:
    text = f"class_name{separator}default\nWidth{separator}2"

    result = create_simple_object_bulk(text)

    assert names(result) == ["Width"]
    assert result[0]().value == 2


@pytest.mark.parametrize("header", ["class_name", '"class_name"', "  class_name  "], ids=["bare", "quoted", "padded"])
def test_a_first_line_that_is_only_class_name_is_csv_with_one_column(header) -> None:
    # One column and no default: the constant creator refuses Width, so it was read as a table
    with pytest.raises(SimpleDefinitionError) as caught:
        create_simple_object_bulk(f"{header}\nWidth")

    assert caught.value.error_name == "CONSTANT_CREATOR_DEFAULT_MISSING_ERROR"


def test_a_first_line_with_class_name_among_other_words_but_no_separator_is_yaml(tmp_path) -> None:
    pytest.importorskip("yaml")

    assert refused(lambda: create_simple_object_bulk("class_name: Width\n")) == "OBJECT_BULK_DATA_NOT_LIST_ERROR"


def test_a_first_line_with_a_separator_but_no_class_name_is_yaml() -> None:
    assert refused(lambda: create_simple_object_bulk("name,default\nWidth,2")) == "OBJECT_BULK_DATA_NOT_LIST_ERROR"


def test_the_rest_is_yaml() -> None:
    pytest.importorskip("yaml")

    assert names(create_simple_object_bulk("- class_name: Width\n  default: 2\n")) == ["Width"]


def test_an_empty_text_is_read_as_yaml_and_is_not_a_list() -> None:
    pytest.importorskip("yaml")

    assert refused(lambda: create_simple_object_bulk("")) == "OBJECT_BULK_DATA_NOT_LIST_ERROR"


# Neither a sequence nor a text.
@pytest.mark.parametrize("source", [5, None, {"class_name": "A", "default": 1}, b"[]", {1}], ids=["number", "none", "dict", "bytes", "set"])
def test_anything_else_is_refused(source) -> None:
    assert refused(lambda: create_simple_object_bulk(source)) == "OBJECT_BULK_UNSUPPORTED_SOURCE_ERROR"
