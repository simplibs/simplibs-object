from typing import Any
from simplibs.sentinels import UNSET
# Outers
from .._validations import raise_bulk_csv_callable_not_supported


def convert_callable(
    raw: str | None,
    param_name: str,
) -> Any:
    """Convert a cell of a callable column: only an empty cell is allowed.

    Args:
        raw: The text of the cell.
        param_name: The column, for the message.

    Returns:
        `UNSET` for an empty cell.
    """

    # 1. An empty cell has no callable
    if not raw or raw.strip() == "":
        return UNSET

    # 2. A CSV file cannot carry a callable
    raise_bulk_csv_callable_not_supported(param_name)


_DESIGN_NOTES = """
# convert_callable — A Cell of a Callable Column

## Purpose
The columns `validate`, `logic` and `decompose` would hold Python callables, which a CSV file cannot carry. An empty
cell is accepted, and any other content ends in `raise_bulk_csv_callable_not_supported`.
"""
