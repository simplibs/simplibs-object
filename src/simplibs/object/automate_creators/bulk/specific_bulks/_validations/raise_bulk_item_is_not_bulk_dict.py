from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_item_is_not_bulk_dict(
    item: Any,
    index: int,
) -> NoReturn:
    """Raise the error for an item of a bulk sequence that is not a `BulkCase`.

    Args:
        item: The item.
        index: Its position in the sequence.
    """

    # 1. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_ITEM_IS_NOT_BULK_DICT_ERROR",
        label="bulk item",
        expected="An instance of BulkCase",
        value=type(item).__name__,
        problem=(
            f"Element at index {index} in the bulk creation sequence is not a 'BulkCase' instance "
            f"(received type '{type(item).__name__}')."
        ),
        context="Attempted to perform bulk object generation using 'create_simple_object_bulk_from_bulk_case_class'.",
        how_to_fix=(
            "Ensure all items passed to bulk creation are wrapped in 'BulkCase' specification instances.",
            "Example: create_simple_object_bulk_from_bulk_case_class([BulkCase(class_name='MyConst', default=10), ...])",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_bulk_item_is_not_bulk_dict — An item of a bulk sequence that is not a `bulkcase`

## Purpose
The runner for `BulkCase` instances calls this function for an item of another type.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_BULK_ITEM_IS_NOT_BULK_DICT_ERROR`.
"""
