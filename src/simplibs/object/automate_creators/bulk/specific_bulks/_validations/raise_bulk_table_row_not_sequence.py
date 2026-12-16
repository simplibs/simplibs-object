from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_table_row_not_sequence(
    row: Any,
    index: int,
) -> NoReturn:
    """Raise the error for a row of a table that is not a list or a tuple.

    Args:
        row: The row.
        index: Its position in the table.
    """

    # 1. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_TABLE_ROW_NOT_SEQUENCE_ERROR",
        label="bulk row",
        expected="A list or tuple representing a 2D table row",
        value=type(row).__name__,
        problem=(
            f"Row at index {index} in the 2D bulk table input is not a sequence "
            f"(received type '{type(row).__name__}')."
        ),
        context="Attempted bulk creation using 'create_simple_object_bulk_from_table'.",
        how_to_fix=(
            "Ensure every row inside the 2D matrix is wrapped in a list or tuple.",
            "Example format: [[class_name, default, ...], [class_name_2, default_2, ...]]",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_bulk_table_row_not_sequence — A row of a table that is not a list or a tuple

## Purpose
The runner for a table expects every row to be a list or a tuple. It calls this function for any other row.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_BULK_TABLE_ROW_NOT_SEQUENCE_ERROR`.
"""
