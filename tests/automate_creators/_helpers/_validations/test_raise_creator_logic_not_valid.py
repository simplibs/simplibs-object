from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._helpers._validations import raise_creator_logic_not_valid

PARAMS = [
    pytest.param(("width", "height"), "2 positional argument(s), or a function '(cls, width, height)'", "lambda width, height: ...", id="two"),
    pytest.param((), "0 positional argument(s), or a function '(cls)'", "lambda : ...", id="none"),
]


@pytest.mark.parametrize(("params_name", "expected_tail", "short_example"), PARAMS)
def test_raise_creator_logic_not_valid_contract(subtests: Any, params_name, expected_tail, short_example) -> None:
    logic = object()
    full_params = ", ".join(("cls", *params_name))

    exc = assert_exception_function(
        subtests,
        raise_creator_logic_not_valid,
        invalid_params=(logic, "Area", params_name),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR",
        label="logic",
        expected=f"A callable with {expected_tail}.",
        value=logic,
        problem="The 'logic' argument of the composite 'Area' cannot be used as a rule.",
        context="Dynamic creator for the composite class 'Area'.",
        how_to_fix=(
            "Pass a callable that takes the values of the inners and returns the value of the composite.",
            f"Short form: any callable with one positional argument per inner, e.g. '{short_example}'.",
            f"Full form: a function '({full_params})', as '_logic' of a class.",
            "A function with other parameters, a number or None cannot be used.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
