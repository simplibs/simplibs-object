import pytest

from simplibs.base.exceptions import SimpleDefinitionError, SimpleRuntimeError
from simplibs.object.automate_creators.bulk.specific_bulks import create_simple_object_bulk_from_dicts


@pytest.mark.parametrize("make", [list, tuple], ids=["list", "tuple"])
def test_every_dict_gives_its_class_in_order(make) -> None:
    result = create_simple_object_bulk_from_dicts(make([{"class_name": "Width", "default": 2}, {"class_name": "Name", "default": "x"}]))

    assert [item.__name__ for item in result] == ["Width", "Name"]
    assert [item().value for item in result] == [2, "x"]


def test_a_dict_may_carry_everything_that_a_case_has(width_class, height_class) -> None:
    (result,) = create_simple_object_bulk_from_dicts(
        [
            {
                "class_name": "Area",
                "inners": (width_class, height_class),
                "logic": lambda width, height: width * height,
                "validate": lambda value: value > 0,
                "decompose": lambda value: (value // 3, 3),
                "return_instance": True,
                "mutable": False,
            }
        ]
    )

    assert result.value == 6


def test_no_dict_gives_nothing() -> None:
    assert create_simple_object_bulk_from_dicts([]) == []


@pytest.mark.parametrize("bad", ["text", 5, None, {"class_name": "A", "default": 1}], ids=["text", "number", "none", "dict"])
def test_an_input_that_is_not_a_list_or_a_tuple_is_refused(bad) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        create_simple_object_bulk_from_dicts(bad)

    assert caught.value.error_name == "OBJECT_BULK_INPUT_NOT_SEQUENCE_ERROR"


def refused(call) -> SimpleRuntimeError:
    with pytest.raises(SimpleRuntimeError) as caught:
        call()
    return caught.value


def test_a_key_that_a_case_does_not_know_is_refused_by_its_own_card() -> None:
    error = refused(lambda: create_simple_object_bulk_from_dicts([{"class_name": "A", "default": 1, "colour": "red"}]))

    assert error.error_name == "OBJECT_BULK_DICT_NOT_VALID_ERROR"
    assert "index 0" in error.problem
    assert "'colour'" in error.problem
    assert isinstance(error, TypeError)


def test_a_dict_without_a_name_is_refused_by_its_own_card() -> None:
    error = refused(lambda: create_simple_object_bulk_from_dicts([{"default": 1}]))

    assert error.error_name == "OBJECT_BULK_DICT_NOT_VALID_ERROR"
    assert "'class_name'" in error.problem


def test_the_position_of_the_bad_dict_is_in_the_card() -> None:
    error = refused(lambda: create_simple_object_bulk_from_dicts([{"class_name": "A", "default": 1}, {"class_name": "B", "default": 1, "x": 1}]))

    assert "index 1" in error.problem


def test_a_key_that_is_not_text_is_refused_by_the_card_and_not_by_python() -> None:
    error = refused(lambda: create_simple_object_bulk_from_dicts([{"class_name": "A", "default": 1, 5: "x"}]))

    assert error.error_name == "OBJECT_BULK_DICT_NOT_VALID_ERROR"
    assert "'5'" in error.problem


def test_the_unknown_keys_are_listed_in_order() -> None:
    error = refused(lambda: create_simple_object_bulk_from_dicts([{"class_name": "A", "default": 1, "zeta": 1, "alpha": 2}]))

    assert "'alpha', 'zeta'" in error.problem


@pytest.mark.parametrize("item", [1, "text", None, ["class_name", "A"], ("class_name", "A")], ids=["number", "text", "none", "list", "tuple"])
def test_an_item_that_is_not_a_dict_is_refused_by_its_own_card(item) -> None:
    error = refused(lambda: create_simple_object_bulk_from_dicts([{"class_name": "A", "default": 1}, item]))

    assert error.error_name == "OBJECT_BULK_ITEM_IS_NOT_DICT_ERROR"
    assert "index 1" in error.problem
    assert isinstance(error, TypeError)


def test_nothing_is_created_when_a_later_dict_is_not_valid() -> None:
    created = []

    def logic_that_would_run(value):
        created.append(value)
        return True

    with pytest.raises(SimpleRuntimeError):
        create_simple_object_bulk_from_dicts([{"class_name": "A", "default": 1, "validate": logic_that_would_run}, {"nonsense": 1}])

    assert created == []


def test_a_dict_that_defines_nothing_valid_is_refused_by_the_case() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_simple_object_bulk_from_dicts([{"class_name": "A"}])

    assert caught.value.error_name == "CONSTANT_CREATOR_DEFAULT_MISSING_ERROR"
