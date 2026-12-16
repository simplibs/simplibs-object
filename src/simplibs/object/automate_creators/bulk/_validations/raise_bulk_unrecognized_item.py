from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_unrecognized_item(
    first_item: Any,
) -> NoReturn:
    """Raise the error for a sequence whose first item has no supported form.

    Args:
        first_item: The first item of the sequence.
    """

    # 1. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_UNRECOGNIZED_ITEM_ERROR",
        label="bulk item",
        expected="A sequence of BulkCase instances, dicts or table rows (lists or tuples)",
        value=type(first_item).__name__,
        problem=(
            f"The first item of the bulk sequence has the type '{type(first_item).__name__}', "
            "which 'create_simple_object_bulk' cannot recognize."
        ),
        context="Attempted bulk creation using 'create_simple_object_bulk'.",
        how_to_fix=(
            "Pass a list or tuple of BulkCase instances, of dicts or of table rows.",
            "Example: create_simple_object_bulk([{'class_name': 'MyConstant', 'default': 100}])",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_bulk_unrecognized_item — A Sequence of an Unknown Kind

## Purpose
`create_simple_object_bulk` chooses a runner by the first item of a sequence. It calls this function when the
item is neither a `BulkCase`, a dict, nor a list or tuple.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_BULK_UNRECOGNIZED_ITEM_ERROR`.
"""
