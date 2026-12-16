import functools
import inspect
import operator

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.object.automate_creators._helpers import process_logic

NAMES = ["width", "height"]


def named(cls, width, height):
    return width * height


def without_class(first, second):
    return first - second


def parameters(function) -> list[str]:
    return list(inspect.signature(function, follow_wrapped=False).parameters)


def test_a_function_with_the_class_is_returned_as_it_is() -> None:
    assert process_logic(named, NAMES, "Area") is named


def test_a_lambda_with_the_class_is_returned_as_it_is() -> None:
    full = lambda cls, width, height: width * height

    assert process_logic(full, NAMES, "Area") is full


def test_a_lambda_is_wrapped_into_a_method_with_the_class_and_one_parameter_per_inner() -> None:
    wrapped = process_logic(lambda a, b: a * b, NAMES, "Area")

    assert parameters(wrapped) == ["cls", "width", "height"]
    assert wrapped.__name__ == "_logic"


def test_a_named_function_without_the_class_is_wrapped_as_well() -> None:
    wrapped = process_logic(without_class, NAMES, "Area")

    assert wrapped is not without_class
    assert wrapped(None, 5, 3) == 2


def test_the_wrapper_passes_the_values_to_the_function_in_order() -> None:
    wrapped = process_logic(lambda first, second: (first, second), NAMES, "Area")

    assert wrapped(None, 3, 4) == (3, 4)
    assert wrapped(None, height=4, width=3) == (3, 4)


def test_the_wrapper_knows_the_function_of_the_user() -> None:
    user = lambda a, b: a * b

    assert process_logic(user, NAMES, "Area").__wrapped__ is user


def test_the_names_may_come_from_any_iterable() -> None:
    wrapped = process_logic(lambda a, b: a - b, iter(NAMES), "Area")

    assert parameters(wrapped) == ["cls", "width", "height"]


def test_a_lambda_without_inners_gets_only_the_class() -> None:
    wrapped = process_logic(lambda: 7, [], "Area")

    assert parameters(wrapped) == ["cls"]
    assert wrapped(None) == 7


def test_a_wrapper_wants_every_parameter() -> None:
    wrapped = process_logic(lambda a, b: a + b, NAMES, "Area")

    with pytest.raises(TypeError):
        wrapped(None, 1)


@pytest.mark.parametrize(
    ("function", "names", "arguments", "expected"),
    [
        (len, ["text"], ("abc",), 3),
        (operator.mul, NAMES, (4, 5), 20),
        (functools.partial(lambda a, b, c: a + b + c, 1), NAMES, (2, 3), 6),
    ],
    ids=["builtin", "operator", "partial"],
)
def test_a_callable_that_is_not_a_function_is_wrapped(function, names, arguments, expected) -> None:
    assert process_logic(function, names, "Area")(None, *arguments) == expected


def test_the_rule_is_not_hidden_by_an_inner_with_the_name_of_the_call() -> None:
    wrapped = process_logic(lambda value: value + 1, ["logic"], "Area")

    assert wrapped(None, 4) == 5


def test_the_name_of_the_call_is_moved_until_it_is_free() -> None:
    wrapped = process_logic(lambda a, b: a - b, ["logic", "logic_"], "Area")

    assert wrapped(None, 5, 3) == 2


def test_the_name_of_the_call_is_moved_past_every_inner_that_has_it() -> None:
    wrapped = process_logic(lambda a, b, c: a - b - c, ["logic", "logic_", "logic__"], "Area")

    assert wrapped(None, 9, 3, 2) == 4


def test_an_inner_with_any_other_name_does_not_stop_the_search_for_a_free_name() -> None:
    wrapped = process_logic(lambda a, b: a - b, ["logic", "x"], "Area")

    assert wrapped(None, 5, 3) == 2


@pytest.mark.parametrize(
    "logic",
    [lambda only_one: only_one, lambda a, b, c: a, lambda *, a: a, 5, "a * b", object()],
    ids=["too-few", "too-many", "keyword-only", "number", "text", "object"],
)
def test_a_callable_with_no_usable_form_ends_in_the_card(logic) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process_logic(logic, NAMES, "Area")

    assert caught.value.error_name == "OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR"
    assert "composite 'Area'" in caught.value.problem
