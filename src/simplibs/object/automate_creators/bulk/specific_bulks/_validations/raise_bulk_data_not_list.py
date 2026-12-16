from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_data_not_list(
    data: Any,
    format_name: str,
) -> NoReturn:
    """Raise the error for a JSON or YAML document whose root is not a list.

    Args:
        data: The parsed document.
        format_name: `json` or `yaml`, for the message.
    """

    # 1. The format as it is written in the message
    format_upper = format_name.upper()

    # 2. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_DATA_NOT_LIST_ERROR",
        label="bulk data",
        expected=f"A list/array of dictionary objects in {format_upper} root",
        value=type(data).__name__,
        problem=(
            f"Parsed {format_upper} payload root must be a list of definition objects, "
            f"received type '{type(data).__name__}' instead."
        ),
        context=f"Attempted bulk creation from parsed {format_upper} data.",
        how_to_fix=(
            f"Ensure the top-level structure in your {format_upper} is a list/array (e.g. '[{{...}}, {{...}}]').",
            "Single objects or key-value maps at root level are not supported for bulk generation.",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_bulk_data_not_list — A json or yaml document whose root is not a list

## Purpose
The runners for JSON and YAML expect a list of definitions at the root of the document. They call this function
when the parsed root is anything else.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it as well.
`error_name` is `OBJECT_BULK_DATA_NOT_LIST_ERROR`.
"""
