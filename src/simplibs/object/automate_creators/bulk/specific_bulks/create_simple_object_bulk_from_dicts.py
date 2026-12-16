from dataclasses import fields
from typing import Any
# Outers
from ..BulkCase import BulkCase
# Inners
from .create_simple_object_bulk_from_bulk_case_class import (
    create_simple_object_bulk_from_bulk_case_class,
)
from ._validations import raise_bulk_input_not_sequence, raise_bulk_item_is_not_dict, raise_bulk_dict_not_valid


def create_simple_object_bulk_from_dicts(
    dicts: list[dict[str, Any]],
) -> list[Any]:
    """Create many classes or instances from dictionaries.

    Args:
        dicts: A list or tuple of dictionaries; the keys are the arguments of `BulkCase`.

    Returns:
        The created classes or instances.

    Raises:
        SimpleRuntimeError: If `dicts` is not a list or a tuple, an item is not a dictionary, or a dictionary has
            keys that `BulkCase` does not know or no `class_name` (all also a `TypeError`).
    """

    # 1. A list or a tuple
    if not isinstance(dicts, (list, tuple)):
        raise_bulk_input_not_sequence(
            value=dicts,
            runner_name="create_simple_object_bulk_from_dicts",
            expected_items_description="dictionaries",
        )

    # 2. One BulkCase per dictionary
    allowed = {field.name for field in fields(BulkCase)}
    bulk = []
    for index, item in enumerate(dicts):
        # 2.1 A dictionary
        if not isinstance(item, dict):
            raise_bulk_item_is_not_dict(item, index)

        # 2.2 Only keys that a case has, and the name it needs
        unknown = tuple(sorted(str(key) for key in item if key not in allowed))
        missing = () if "class_name" in item else ("class_name",)
        if unknown or missing:
            raise_bulk_dict_not_valid(index, unknown, missing)

        bulk.append(BulkCase(**item))

    # 3. Create them
    return create_simple_object_bulk_from_bulk_case_class(tuple(bulk))


_DESIGN_NOTES = """
# create_simple_object_bulk_from_dicts — Bulk Creation From Dictionaries

## Purpose
The runner for plain dictionaries. The JSON and YAML runners end here, once they have parsed their text.
"""
