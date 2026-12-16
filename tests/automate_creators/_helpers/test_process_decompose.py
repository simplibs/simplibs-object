import inspect

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.object.automate_creators._helpers import process_decompose


def named(cls, value):
    return value // 3, 3


def without_class(value):
    return value // 3, 3


def parameters(function) -> list[str]:
    return list(inspect.signature(function, follow_wrapped=False).parameters)


def test_a_function_with_the_class_is_returned_as_it_is() -> None:
    assert process_decompose(named, "Area") is named


def test_a_lambda_with_the_class_is_returned_as_it_is() -> None:
    full = lambda cls, value: (value // 3, 3)

    assert process_decompose(full, "Area") is full


def test_a_lambda_is_wrapped_into_a_method_with_the_class_and_the_value() -> None:
    wrapped = process_decompose(lambda value: (value // 3, 3), "Area")

    assert parameters(wrapped) == ["cls", "value"]
    assert wrapped.__name__ == "_decompose"


def test_a_named_function_without_the_class_is_wrapped_as_well() -> None:
    wrapped = process_decompose(without_class, "Area")

    assert wrapped is not without_class
    assert wrapped(None, 15) == (5, 3)


def test_the_wrapper_passes_only_the_value_to_the_function() -> None:
    wrapped = process_decompose(lambda value: (value // 3, 3), "Area")

    assert wrapped(None, 15) == (5, 3)
    assert wrapped(object(), value=9) == (3, 3)


def test_the_wrapper_knows_the_function_of_the_user() -> None:
    user = lambda value: (value, 1)

    assert process_decompose(user, "Area").__wrapped__ is user


def test_a_callable_that_is_not_a_function_is_wrapped() -> None:
    assert process_decompose(lambda value: divmod(value, 3), "Area")(None, 10) == (3, 1)
    assert process_decompose(str.split, "Area")(None, "a b") == ["a", "b"]


@pytest.mark.parametrize(
    "decompose",
    [lambda: (1, 1), lambda a, b: (a, b), lambda *, value: (value, 1), 5, "value", object()],
    ids=["no-parameter", "two-parameters", "keyword-only", "number", "text", "object"],
)
def test_a_callable_with_no_usable_form_ends_in_the_card(decompose) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process_decompose(decompose, "Area")

    assert caught.value.error_name == "OBJECT_CREATOR_DECOMPOSE_NOT_VALID_ERROR"
    assert "composite 'Area'" in caught.value.problem
