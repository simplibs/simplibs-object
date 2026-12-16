from typing import Any
from simplibs.sentinels import UNSET


def get_row_item(
    row: list[Any] | tuple[Any, ...],
    index: int,
    default: Any = UNSET,
) -> Any:
    """Read an item of a table row, or a default when the row is shorter.

    Args:
        row: The row.
        index: The position of the item.
        default: What to return when the row has no such position.

    Returns:
        The item, or `default`.
    """

    # 1. The item, or the default for a short row
    return row[index] if len(row) > index else default


_DESIGN_NOTES = """
# get_row_item — An Item of a Table Row

## Purpose
A row of a table may be shorter than the columns of `BulkCase`; the missing columns take a default.

## Notes
- The default is `UNSET`, not `None`, because `None` is a value too.
"""
