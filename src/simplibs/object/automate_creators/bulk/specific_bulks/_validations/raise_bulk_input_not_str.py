from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_input_not_str(
    value: Any,
    format_name: str,
) -> NoReturn:
    """Raise the error for a bulk text input that is not a string.

    Args:
        value: The input.
        format_name: `csv`, `json` or `yaml`, for the message.
    """

    # 1. The format as it is written in the message
    format_upper = format_name.upper()

    # 2. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_INPUT_NOT_STR_ERROR",
        label="bulk input",
        expected=f"A raw {format_upper} content string",
        value=type(value).__name__,
        problem=(
            f"Bulk creation input for {format_upper} must be a string, "
            f"received type '{type(value).__name__}' instead."
        ),
        context=f"Attempted to parse bulk definitions using 'create_simple_object_bulk_from_{format_name.lower()}'.",
        how_to_fix=(
            f"Ensure the input provided to 'create_simple_object_bulk_from_{format_name.lower()}' is a valid string.",
            "If reading from a file, make sure to read its text content first (e.g., path.read_text()).",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_bulk_input_not_str — A bulk text input that is not a string

## Purpose
The runners for CSV, JSON and YAML expect the content as a string. They call this function for any other input.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_BULK_INPUT_NOT_STR_ERROR`.
"""
