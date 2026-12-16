import json
from typing import Any
# Inners
from .create_simple_object_bulk_from_dicts import create_simple_object_bulk_from_dicts
from ._validations import (
    raise_bulk_data_not_list,
    raise_bulk_decode_failed,
    raise_bulk_input_not_str,
)


def create_simple_object_bulk_from_json(
    json_string: str,
) -> list[Any]:
    """Create many classes or instances from a JSON string.

    Args:
        json_string: A JSON array of objects; the keys are the arguments of `BulkCase`.

    Returns:
        The created classes or instances.

    Raises:
        SimpleRuntimeError: If the input is not a string, is not valid JSON, or its root is not a list.
    """

    # 1. A string
    if not isinstance(json_string, str):
        raise_bulk_input_not_str(json_string, "json")

    # 2. Parse it
    try:
        data = json.loads(json_string)
    except json.JSONDecodeError as exc:
        raise_bulk_decode_failed(json_string, "json", exc)

    # 3. The root is a list
    if not isinstance(data, list):
        raise_bulk_data_not_list(data, "json")

    # 4. Create them
    return create_simple_object_bulk_from_dicts(data)


_DESIGN_NOTES = """
# create_simple_object_bulk_from_json — Bulk Creation From JSON

## Purpose
The runner for a JSON string. It parses the text and hands the list of objects to the runner for dictionaries.
"""
