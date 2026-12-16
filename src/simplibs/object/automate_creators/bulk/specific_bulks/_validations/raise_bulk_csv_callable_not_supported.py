from typing import NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_csv_callable_not_supported(
    param_name: str,
) -> NoReturn:
    """Raise the error for a CSV column that holds a callable.

    Args:
        param_name: The column that holds a value that would have to be a callable.
    """

    # 1. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_CSV_CALLABLE_NOT_SUPPORTED_ERROR",
        label=param_name,
        expected=f"Empty field or omit column '{param_name}' in CSV file",
        value=param_name,
        problem=(
            f"CSV bulk creation does not support executable Python callables or functions "
            f"for parameter '{param_name}'."
        ),
        context="Attempted to parse callable logic or validation handlers from a flat CSV text stream.",
        how_to_fix=(
            f"Remove value from '{param_name}' column when creating objects from CSV.",
            "If your dynamic objects require 'logic', 'validate', or 'decompose' callables, "
            "use JSON, YAML, or direct Python dicts / BulkCase objects instead.",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_bulk_csv_callable_not_supported — A csv column that holds a callable

## Purpose
A CSV file is flat text, so it cannot carry a Python callable. The runner for CSV calls this function when the
`validate`, `logic` or `decompose` column is not empty.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it as well.
`error_name` is `OBJECT_BULK_CSV_CALLABLE_NOT_SUPPORTED_ERROR`.
"""
