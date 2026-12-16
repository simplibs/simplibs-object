from typing import Any
# Outers
from ..BulkCase import BulkCase
# Inners
from .create_simple_object_bulk_from_bulk_case_class import (
    create_simple_object_bulk_from_bulk_case_class,
)
from ._helpers import get_row_item
from ._validations import raise_bulk_input_not_sequence, raise_bulk_table_row_not_sequence


def create_simple_object_bulk_from_table(
    table: list[list[Any]],
) -> list[Any]:
    """Create many classes or instances from the rows of a table.

    Args:
        table: A list or tuple of rows. The columns are `class_name`, `default`, `value_type`, `validate`,
            `logic`, `decompose` and `return_instance`; a short row leaves the rest at their defaults.

    Returns:
        The created classes or instances.

    Raises:
        SimpleRuntimeError: If `table` or one of its rows is not a list or a tuple.
    """

    # 1. A list or a tuple
    if not isinstance(table, (list, tuple)):
        raise_bulk_input_not_sequence(
            value=table,
            runner_name="create_simple_object_bulk_from_table",
            expected_items_description="2D table rows (lists/tuples)",
        )

    # 2. One BulkCase per row
    bulk = []
    for index, row in enumerate(table):
        # 2.1 A row is a list or a tuple
        if not isinstance(row, (list, tuple)):
            raise_bulk_table_row_not_sequence(row, index)

        # 2.2 The columns in their order
        bulk.append(
            BulkCase(
                class_name=get_row_item(row, 0),
                default=get_row_item(row, 1),
                value_type=get_row_item(row, 2),
                validate=get_row_item(row, 3),
                logic=get_row_item(row, 4),
                decompose=get_row_item(row, 5),
                return_instance=get_row_item(row, 6, False),
            )
        )

    # 3. Create them
    return create_simple_object_bulk_from_bulk_case_class(tuple(bulk))


_DESIGN_NOTES = """
# create_simple_object_bulk_from_table — Bulk Creation From a Table

## Purpose
The runner for a list of rows, where the position of an item is its column.

## Notes
- A column that a row does not reach is `UNSET`, except `return_instance`, which is `False`.
"""
