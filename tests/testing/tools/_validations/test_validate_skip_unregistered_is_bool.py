from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.testing.tools._validations import validate_skip_unregistered_is_bool

NOT_BOOLS = [
    pytest.param(1, id="one"),
    pytest.param(0, id="zero"),
    pytest.param("True", id="text"),
    pytest.param(None, id="none"),
    pytest.param([], id="list"),
]


@pytest.mark.parametrize("candidate", NOT_BOOLS)
def test_validate_skip_unregistered_is_bool_contract(subtests: Any, candidate) -> None:
    exc = assert_exception_function(
        subtests,
        validate_skip_unregistered_is_bool,
        invalid_params=(candidate,),
        valid_params=(True,),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_RANDOMIZE_SKIP_UNREGISTERED_IS_BOOL_ERROR",
        label="skip_unregistered",
        expected="A boolean value (True or False).",
        value=type(candidate).__name__,
        problem=(
            "skip_unregistered parameter must be a boolean flag.",
            f"Received type '{type(candidate).__name__}' instead of 'bool'.",
        ),
        context=(f"Received argument: {candidate!r}",),
        how_to_fix=("Pass True or False for skip_unregistered.",),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


@pytest.mark.parametrize("flag", [True, False])
def test_both_flags_are_fine(flag) -> None:
    validate_skip_unregistered_is_bool(flag)
