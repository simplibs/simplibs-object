from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.testing.tools._validations import validate_retries_is_int

NOT_INTS = [
    pytest.param(1.5, id="float"),
    pytest.param("5", id="text"),
    pytest.param(None, id="none"),
    pytest.param(True, id="bool-is-not-a-count"),
    pytest.param(False, id="bool-false"),
]


@pytest.mark.parametrize("retries", NOT_INTS)
def test_validate_retries_is_int_contract(subtests: Any, retries) -> None:
    exc = assert_exception_function(
        subtests,
        validate_retries_is_int,
        invalid_params=(retries,),
        valid_params=(5,),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_RANDOMIZE_RETRIES_IS_INT_ERROR",
        label="retries",
        expected="An integer instance representing attempt count.",
        value=type(retries).__name__,
        problem=(
            "Retries parameter must be an integer.",
            f"Received type '{type(retries).__name__}' instead of 'int'.",
        ),
        context=(f"Received argument: {retries!r}",),
        how_to_fix=(
            "Pass an integer value for retries, e.g. retries=5.",
            "Do not pass floats, strings, or boolean flags as retries.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


@pytest.mark.parametrize("retries", [0, 1, -3, 10**6])
def test_any_int_is_an_int(retries) -> None:
    validate_retries_is_int(retries)
