from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_input_not_sequence

ROWS = [
    pytest.param("abc", "str", "create_simple_object_bulk_from_dicts", "dictionaries", id="text-for-dicts"),
    pytest.param(5, "int", "create_simple_object_bulk_from_table", "2D table rows (lists/tuples)", id="number-for-table"),
    pytest.param({1: 2}, "dict", "create_simple_object_bulk_from_dicts", "dictionaries", id="dict-for-dicts"),
]


@pytest.mark.parametrize(("value", "type_name", "runner", "items"), ROWS)
def test_raise_bulk_input_not_sequence_contract(subtests: Any, value, type_name, runner, items) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_input_not_sequence,
        invalid_params=(value, runner, items),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_INPUT_NOT_SEQUENCE_ERROR",
        label="bulk input",
        expected=f"A list or tuple of {items}",
        value=type_name,
        problem=(
            f"Input provided to '{runner}' must be a sequence (list or tuple), "
            f"received type '{type_name}' instead."
        ),
        context=f"Attempted bulk creation using runner '{runner}'.",
        how_to_fix=(
            f"Wrap your definition elements in a list or tuple before passing them to '{runner}'.",
            f"Example: {runner}([element_1, element_2])",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
