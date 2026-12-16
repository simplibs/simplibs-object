import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.object.automate_creators._helpers import calculate_default


def test_it_gives_what_the_logic_gives() -> None:
    assert calculate_default(lambda cls, width, height: width * height, (2, 3)) == 6


def test_the_logic_is_called_with_none_in_place_of_the_class() -> None:
    received: list = []

    def logic(cls, *params):
        received.append((cls, params))
        return 1

    calculate_default(logic, (2, 3))

    assert received == [(None, (2, 3))]


def test_a_logic_without_parameters_is_called_too() -> None:
    assert calculate_default(lambda cls: "x", ()) == "x"


def test_a_value_of_any_type_is_returned_as_it_is() -> None:
    value = [1, 2]

    assert calculate_default(lambda cls: value, ()) is value


@pytest.mark.parametrize("error", [ZeroDivisionError("x"), KeyError("k"), ValueError("v"), TypeError("t")])
def test_a_logic_that_fails_ends_in_the_card_and_keeps_the_type_of_the_error(error) -> None:
    def logic(cls, *params):
        raise error

    with pytest.raises(SimpleDefinitionError) as caught:
        calculate_default(logic, (1,))

    assert caught.value.error_name == "OBJECT_CREATOR_CALCULATE_DEFAULT_FAILED_ERROR"
    assert isinstance(caught.value, type(error))


def test_the_card_says_what_went_wrong() -> None:
    def logic(cls, a):
        return 1 / a

    with pytest.raises(SimpleDefinitionError) as caught:
        calculate_default(logic, (0,))

    assert caught.value.problem == (
        "Failed to infer default value using logic function 'logic'. Execution raised ZeroDivisionError: division by zero"
    )
