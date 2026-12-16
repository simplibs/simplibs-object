from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_table_row_not_sequence

ROWS = [
    pytest.param("text", 0, "str", id="text-first"),
    pytest.param({"a": 1}, 2, "dict", id="dict-third"),
    pytest.param(5, 7, "int", id="number-eighth"),
]


@pytest.mark.parametrize(("row", "index", "type_name"), ROWS)
def test_raise_bulk_table_row_not_sequence_contract(subtests: Any, row, index, type_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_table_row_not_sequence,
        invalid_params=(row, index),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_TABLE_ROW_NOT_SEQUENCE_ERROR",
        label="bulk row",
        expected="A list or tuple representing a 2D table row",
        value=type_name,
        problem=(
            f"Row at index {index} in the 2D bulk table input is not a sequence "
            f"(received type '{type_name}')."
        ),
        context="Attempted bulk creation using 'create_simple_object_bulk_from_table'.",
        how_to_fix=(
            "Ensure every row inside the 2D matrix is wrapped in a list or tuple.",
            "Example format: [[class_name, default, ...], [class_name_2, default_2, ...]]",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
