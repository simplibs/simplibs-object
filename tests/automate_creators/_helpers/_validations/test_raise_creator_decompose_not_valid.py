from typing import Any

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._helpers._validations import raise_creator_decompose_not_valid


def test_raise_creator_decompose_not_valid_contract(subtests: Any) -> None:
    decompose = object()

    exc = assert_exception_function(
        subtests,
        raise_creator_decompose_not_valid,
        invalid_params=(decompose, "Area"),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_DECOMPOSE_NOT_VALID_ERROR",
        label="decompose",
        expected="A callable with one positional argument, or a function '(cls, value)'.",
        value=decompose,
        problem="The 'decompose' argument of the composite 'Area' cannot be used as a handler.",
        context="Dynamic creator for the composite class 'Area'.",
        how_to_fix=(
            "Pass a callable that takes the value of the composite and returns a tuple of the values of the inners.",
            "Short form: any callable with one positional argument, e.g. 'lambda value: (value // 3, 3)'.",
            "Full form: a function '(cls, value)', as '_decompose' of a class.",
            "A function with other parameters, a number or None cannot be used.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
