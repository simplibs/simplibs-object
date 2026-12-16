from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.metadata.init_processors.methods.decompose_method._validations import raise_decompose_invalid_outcome_length

ROWS = [
    # (what `_decompose` returned, how many items that is)
    pytest.param((1,), 1, id="too-short"),
    pytest.param((1, 2, 3), 3, id="too-long"),
    pytest.param((), 0, id="empty"),
]


@pytest.mark.parametrize(("outcome", "count"), ROWS)
def test_raise_decompose_invalid_outcome_length_contract(
    subtests: Any, width_class, height_class, area_class, outcome, count,
) -> None:
    exc = assert_exception_function(
        subtests,
        raise_decompose_invalid_outcome_length,
        invalid_params=(outcome, (width_class, height_class), area_class),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_DECOMPOSE_LENGTH_MISMATCH_ERROR",
        label="_decompose result",
        value=outcome,
        expected="('width', 'height')",
        problem=f"Expected 2 items, received {count}.",
        context="Metadata validation for: Area._decompose",
        how_to_fix=(
            "The '_decompose' method must return values matching the defined inner elements.",
            "Ensure the return tuple contains exactly 2 items.",
            "Expected order: width, height.",
            "Example based on default values:",
            "    return (2, 3)",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
