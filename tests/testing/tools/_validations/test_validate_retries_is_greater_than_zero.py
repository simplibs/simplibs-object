from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.testing.tools._validations import validate_retries_is_greater_than_zero

TOO_SMALL = [pytest.param(0, id="zero"), pytest.param(-1, id="minus-one"), pytest.param(-100, id="minus-hundred")]


@pytest.mark.parametrize("retries", TOO_SMALL)
def test_validate_retries_is_greater_than_zero_contract(subtests: Any, retries) -> None:
    exc = assert_exception_function(
        subtests,
        validate_retries_is_greater_than_zero,
        invalid_params=(retries,),
        valid_params=(1,),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_RANDOMIZE_RETRIES_IS_GREATER_THAN_ZERO_ERROR",
        label="retries",
        expected="An integer strictly greater than 0 (e.g. 1, 5, 10).",
        value=retries,
        problem=(
            "Retries parameter must be a positive non-zero integer.",
            f"Received value {retries}, which allows zero attempts for value generation.",
        ),
        context=(f"Configured retries count: {retries}",),
        how_to_fix=(
            "Provide a retries value >= 1 (default recommended is 5).",
            "Do not pass zero or negative numbers as retries count.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)


@pytest.mark.parametrize("retries", [1, 2, 5, 1000])
def test_a_positive_number_is_fine(retries) -> None:
    validate_retries_is_greater_than_zero(retries)
