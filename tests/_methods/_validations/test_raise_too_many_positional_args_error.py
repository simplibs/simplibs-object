from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object._methods._validations import raise_too_many_positional_args_error

COUNTS = [
    pytest.param(3, 2, id="one-too-many"),
    pytest.param(10, 2, id="many-too-many"),
    pytest.param(1, 0, id="no-inner-allowed"),
]


@pytest.mark.parametrize(("given_count", "allowed_count"), COUNTS)
def test_raise_too_many_positional_args_error_contract(subtests: Any, area_class, given_count, allowed_count) -> None:
    exc = assert_exception_function(
        subtests,
        raise_too_many_positional_args_error,
        invalid_params=(area_class, given_count, allowed_count),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_CALCULATE_TOO_MANY_ARGS_ERROR",
        label="args",
        value=f"{given_count} positional arguments",
        expected=f"At most {allowed_count} positional arguments matching inner elements",
        problem=(
            "The class 'Area' received more positional arguments than "
            "the number of defined inner elements."
        ),
        context=(
            "During parameter processing for 'Area.calculate_value', the "
            "system detected an argument count mismatch."
        ),
        how_to_fix=(
            f"Provide no more than {allowed_count} positional arguments.",
            "If you intended to use named parameters, pass them as keyword arguments.",
            "Ensure that each positional argument corresponds to an inner element "
            "in the order defined by the class.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
