from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_item_is_not_dict(
    item: Any,
    index: int,
) -> NoReturn:
    """Raise the error for an item of a list of dictionaries that is not a dictionary.

    Args:
        item: The item.
        index: Its position in the list.
    """

    # 1. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_ITEM_IS_NOT_DICT_ERROR",
        label="bulk item",
        expected="A dictionary whose keys are the arguments of BulkCase",
        value=type(item).__name__,
        problem=f"Element at index {index} of the list is not a dictionary (received type '{type(item).__name__}').",
        context="Attempted to perform bulk object generation using 'create_simple_object_bulk_from_dicts'.",
        how_to_fix=(
            "Make every item of the list a dictionary, e.g. {'class_name': 'MyConst', 'default': 10}.",
            "In JSON and YAML the root has to be a list of objects (mappings), not of numbers or text.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_bulk_item_is_not_dict — An Item of a List of Dictionaries That Is Not a Dictionary

## Purpose
The runner for dictionaries, which JSON and YAML also end in, calls this function for an item of another type
(`[1]`, `["text"]`, `- 5`). Without it the dataclass would give a bare `TypeError` about `**` that says nothing
of the list that came from the file.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_BULK_ITEM_IS_NOT_DICT_ERROR`.
"""
