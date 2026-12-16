from typing import NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_unknown_type_name(
    raw: str,
) -> NoReturn:
    """Raise the error for a CSV cell of `value_type` that names none of the four plain types.

    Args:
        raw: The text of the cell.
    """

    # 1. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_UNKNOWN_TYPE_NAME_ERROR",
        label="value_type",
        expected="One of: int, str, float, bool",
        value=raw,
        problem=f"The CSV cell '{raw.strip()}' in the column 'value_type' names no supported type.",
        context="Attempted to read the column 'value_type' of a bulk definition in CSV text.",
        how_to_fix=(
            "Write one of the four names: int, str, float or bool (in any case).",
            "Leave the cell empty to let the creator choose the type from the default.",
            "For any other type use the form with Python objects (`BulkCase` or a list of dicts).",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_bulk_unknown_type_name — An Unknown Type in a CSV Cell

## Purpose
A CSV cell is text, so a type can only be named. Any other name used to become `typing.Any`, which
`isinstance` refuses later with a bare `TypeError`; now the mistake of the file ends here.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it as
well. `error_name` is `OBJECT_BULK_UNKNOWN_TYPE_NAME_ERROR`.
"""
