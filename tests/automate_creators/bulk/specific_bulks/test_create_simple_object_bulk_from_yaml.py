import sys

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.automate_creators.bulk.specific_bulks import create_simple_object_bulk_from_yaml

pytest.importorskip("yaml")


def refused(call) -> str:
    with pytest.raises(SimpleRuntimeError) as caught:
        call()
    return caught.value.error_name


def test_every_item_gives_its_class_in_order() -> None:
    text = "- class_name: Width\n  default: 2\n- class_name: Name\n  default: x\n"

    result = create_simple_object_bulk_from_yaml(text)

    assert [item.__name__ for item in result] == ["Width", "Name"]
    assert [item().value for item in result] == [2, "x"]


def test_the_values_have_the_types_of_yaml() -> None:
    text = "- {class_name: A, default: 1}\n- {class_name: B, default: 1.5}\n- {class_name: C, default: true}\n- {class_name: D, default: '1'}\n"

    result = create_simple_object_bulk_from_yaml(text)

    assert [item.meta.value_type for item in result] == [int, float, bool, str]


def test_an_instance_can_be_asked_for() -> None:
    (result,) = create_simple_object_bulk_from_yaml("- {class_name: Width, default: 2, return_instance: true}")

    assert result.value == 2


def test_an_empty_list_gives_nothing() -> None:
    assert create_simple_object_bulk_from_yaml("[]") == []


@pytest.mark.parametrize("bad", [5, None, b"- a", ["a"]], ids=["number", "none", "bytes", "list"])
def test_an_input_that_is_not_a_string_is_refused(bad) -> None:
    assert refused(lambda: create_simple_object_bulk_from_yaml(bad)) == "OBJECT_BULK_INPUT_NOT_STR_ERROR"


@pytest.mark.parametrize("bad", ["a: [", "- {class_name: A", "key: value: other"], ids=["open-bracket", "open-brace", "double-colon"])
def test_a_text_that_is_not_yaml_is_refused(bad) -> None:
    assert refused(lambda: create_simple_object_bulk_from_yaml(bad)) == "OBJECT_BULK_DECODE_FAILED_ERROR"


@pytest.mark.parametrize("bad", ["class_name: A\ndefault: 1", "5", "text", "", "null"], ids=["mapping", "number", "text", "empty", "null"])
def test_a_root_that_is_not_a_list_is_refused(bad) -> None:
    assert refused(lambda: create_simple_object_bulk_from_yaml(bad)) == "OBJECT_BULK_DATA_NOT_LIST_ERROR"


@pytest.mark.parametrize("text", ["- 1\n- 2\n", "- text\n", "- null\n", "- - 1\n"], ids=["numbers", "text", "null", "list"])
def test_an_item_that_is_not_a_mapping_is_refused_by_its_own_card(text) -> None:
    assert refused(lambda: create_simple_object_bulk_from_yaml(text)) == "OBJECT_BULK_ITEM_IS_NOT_DICT_ERROR"


def test_a_key_that_is_not_text_is_refused_by_the_card_of_the_dictionary() -> None:
    assert refused(lambda: create_simple_object_bulk_from_yaml("- class_name: A\n  default: 1\n  5: x\n")) == "OBJECT_BULK_DICT_NOT_VALID_ERROR"


def test_a_tag_that_would_run_python_is_refused_because_the_reading_is_safe() -> None:
    assert refused(lambda: create_simple_object_bulk_from_yaml("- !!python/name:os.system")) == "OBJECT_BULK_DECODE_FAILED_ERROR"


def test_a_missing_pyyaml_is_reported(monkeypatch) -> None:
    monkeypatch.setitem(sys.modules, "yaml", None)

    assert refused(lambda: create_simple_object_bulk_from_yaml("- {class_name: A, default: 1}")) == "OBJECT_BULK_YAML_IMPORT_FAILED_ERROR"
