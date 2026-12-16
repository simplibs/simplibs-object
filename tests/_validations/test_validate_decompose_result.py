from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object._validations import validate_decompose_result

# What `_decompose` of `Area` (two inners, `Width` and `Height`) must not return.
WRONG_OUTCOMES = [
    pytest.param([1, 3], id="list"),
    pytest.param((1,), id="too-short"),
    pytest.param((1, 2, 3), id="too-long"),
    pytest.param((), id="empty-tuple"),
    pytest.param(None, id="none"),
    pytest.param("ab", id="text-of-two-letters"),
]


@pytest.mark.parametrize("outcome", WRONG_OUTCOMES)
def test_validate_decompose_result_contract(subtests: Any, area_class, outcome) -> None:
    exc = assert_exception_function(
        subtests,
        validate_decompose_result,
        invalid_params=(area_class, 9, outcome),
        valid_params=(area_class, 9, (3, 3)),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_DECOMPOSE_RESULT_ERROR",
        label="_decompose result",
        value=outcome,
        expected="A tuple with 2 items, one per inner: (Width, Height)",
        problem=(
            f"The method '_decompose' of 'Area' returned {outcome!r}, "
            "which is not a tuple with one item per inner."
        ),
        context="Area.decompose_value(9)",
        how_to_fix=(
            "Return a tuple with 2 items, in the order of '_inners': (Width, Height).",
            "Return an item for every inner, also for the value that caused this error.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)


def test_the_items_of_the_tuple_are_not_looked_at(area_class) -> None:
    validate_decompose_result(area_class, 9, ("any", object()))
