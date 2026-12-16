import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.automate_creators.bulk.specific_bulks import create_simple_object_bulk_from_json


def refused(call) -> str:
    with pytest.raises(SimpleRuntimeError) as caught:
        call()
    return caught.value.error_name


def test_every_object_gives_its_class_in_order() -> None:
    result = create_simple_object_bulk_from_json('[{"class_name": "Width", "default": 2}, {"class_name": "Name", "default": "x"}]')

    assert [item.__name__ for item in result] == ["Width", "Name"]
    assert [item().value for item in result] == [2, "x"]


def test_the_values_have_the_types_of_json() -> None:
    result = create_simple_object_bulk_from_json(
        '[{"class_name": "A", "default": 1}, {"class_name": "B", "default": 1.5}, {"class_name": "C", "default": true}]'
    )

    assert [item.meta.value_type for item in result] == [int, float, bool]


def test_an_instance_can_be_asked_for() -> None:
    (result,) = create_simple_object_bulk_from_json('[{"class_name": "Width", "default": 2, "return_instance": true}]')

    assert result.value == 2


def test_an_empty_array_gives_nothing() -> None:
    assert create_simple_object_bulk_from_json("[]") == []


def test_whitespace_around_the_array_does_not_matter() -> None:
    assert len(create_simple_object_bulk_from_json('  \n [{"class_name": "A", "default": 1}] \n')) == 1


@pytest.mark.parametrize("bad", [5, None, b"[]", ["a"]], ids=["number", "none", "bytes", "list"])
def test_an_input_that_is_not_a_string_is_refused(bad) -> None:
    assert refused(lambda: create_simple_object_bulk_from_json(bad)) == "OBJECT_BULK_INPUT_NOT_STR_ERROR"


@pytest.mark.parametrize("bad", ["[1,", "", "not json", "[{'class_name': 'A'}]"], ids=["cut", "empty", "text", "single-quotes"])
def test_a_text_that_is_not_json_is_refused(bad) -> None:
    assert refused(lambda: create_simple_object_bulk_from_json(bad)) == "OBJECT_BULK_DECODE_FAILED_ERROR"


@pytest.mark.parametrize("bad", ['{"class_name": "A", "default": 1}', "5", '"text"', "null", "true"], ids=["object", "number", "text", "null", "true"])
def test_a_root_that_is_not_an_array_is_refused(bad) -> None:
    assert refused(lambda: create_simple_object_bulk_from_json(bad)) == "OBJECT_BULK_DATA_NOT_LIST_ERROR"


@pytest.mark.parametrize("text", ["[1, 2]", '["text"]', "[null]", "[[1]]"], ids=["numbers", "text", "null", "list"])
def test_an_item_that_is_not_an_object_is_refused_by_its_own_card(text) -> None:
    assert refused(lambda: create_simple_object_bulk_from_json(text)) == "OBJECT_BULK_ITEM_IS_NOT_DICT_ERROR"


def test_a_misspelt_key_is_refused_by_its_own_card() -> None:
    assert refused(lambda: create_simple_object_bulk_from_json('[{"class_name": "A", "defualt": 1}]')) == "OBJECT_BULK_DICT_NOT_VALID_ERROR"
