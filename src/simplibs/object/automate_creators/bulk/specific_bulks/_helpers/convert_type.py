from typing import Any
from simplibs.sentinels import UNSET
# Outers
from .._validations import raise_bulk_unknown_type_name


def convert_type(
    raw: str | None,
) -> Any:
    """Convert a cell of the `value_type` column to a type.

    Args:
        raw: The text of the cell.

    Returns:
        `UNSET` for an empty cell, else `int`, `str`, `float` or `bool`.

    Raises:
        SimpleRuntimeError: If the name is none of the four.
    """

    # 1. An empty cell has no type
    if raw is None or raw.strip() == "":
        return UNSET

    # 2. The known names
    types_map = {"int": int, "str": str, "float": float, "bool": bool}
    value_type = types_map.get(raw.strip().lower())

    # 3. Any other name is a mistake of the file
    if value_type is None:
        raise_bulk_unknown_type_name(raw)

    # 4. The type
    return value_type


_DESIGN_NOTES = """
# convert_type — A Cell of the `value_type` Column

## Purpose
A CSV cell holds the name of a type. Only the four plain types can be named; any other name ends in `raise_bulk_unknown_type_name`, because
`Any` cannot be used with `isinstance`.

## Notes
- An empty cell gives `UNSET`, so the creator applies its own default.
"""
