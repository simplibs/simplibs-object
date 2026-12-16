from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object._methods._validations import raise_duplicate_argument_error


@pytest.mark.parametrize("param_name", ["width", "height", "a_longer_name"])
def test_raise_duplicate_argument_error_contract(subtests: Any, area_class, param_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_duplicate_argument_error,
        invalid_params=(area_class, param_name),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_CALCULATE_DUPLICATE_ARGUMENT_ERROR",
        label=param_name,
        value=f"Positional and keyword argument for '{param_name}'",
        expected=f"Parameter '{param_name}' provided either positionally OR as a keyword",
        problem=(
            f"The parameter '{param_name}' was supplied twice when calling "
            "'Area.calculate_value': once as a positional argument and "
            "once as a keyword argument."
        ),
        context=(
            "During parameter processing for 'Area.calculate_value', "
            "the system detected a duplicate argument definition."
        ),
        how_to_fix=(
            "Provide the parameter only once.",
            "If you prefer positional arguments, remove the keyword version.",
            "If you prefer keyword arguments, remove the positional version.",
            "Ensure that each inner element is mapped to exactly one argument.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
