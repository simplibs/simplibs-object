from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object._methods._validations import raise_unknown_parameter_error

UNKNOWN = [
    pytest.param(["depth"], "'depth'", id="one"),
    pytest.param(["depth", "colour"], "'depth', 'colour'", id="two"),
    pytest.param([], "", id="none-left"),
]


@pytest.mark.parametrize(("unknown_params", "formatted"), UNKNOWN)
def test_raise_unknown_parameter_error_contract(subtests: Any, area_class, unknown_params, formatted) -> None:
    exc = assert_exception_function(
        subtests,
        raise_unknown_parameter_error,
        invalid_params=(area_class, unknown_params),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR",
        label="kwargs",
        value=formatted,
        expected="Only parameters matching the inner elements of the composite",
        problem=f"The class 'Area' does not define the following parameters: {formatted}.",
        context=(
            "During parameter processing for 'Area.calculate_value', "
            "the system detected keyword arguments that do not correspond to "
            "any inner element."
        ),
        how_to_fix=(
            "Remove the unknown keyword arguments.",
            "Ensure that each keyword argument matches the name of an inner element.",
            "Check the '_inners' definition of the class to see the valid parameter names.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
