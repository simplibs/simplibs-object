from typing import NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_decode_failed(
    raw_content: str,
    format_name: str,
    original_exception: Exception,
) -> NoReturn:
    """Raise the error for a JSON or YAML string that cannot be parsed.

    Args:
        raw_content: The string that failed.
        format_name: `json` or `yaml`, for the message.
        original_exception: The error of the decoder, shown in the message.
    """

    # 1. The format as it is written in the message
    format_upper = format_name.upper()

    # 2. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_DECODE_FAILED_ERROR",
        label="bulk content",
        expected=f"A valid, syntax-correct {format_upper} formatted string",
        value=raw_content,
        problem=(
            f"Failed to parse provided {format_upper} string into structured data. "
            f"Underlying decoder error: {original_exception}"
        ),
        context=f"Attempted to deserialize bulk object definitions from {format_upper} text stream.",
        how_to_fix=(
            f"Verify that the input string is valid {format_upper} syntax.",
            "Check for common syntax errors like missing quotes, trailing commas, or invalid indentation.",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_bulk_decode_failed — A json or yaml string that cannot be parsed

## Purpose
The runners for JSON and YAML call this function from the `except` branch of the decoder, so the cause of
the failure is kept in the message.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it as well.
`error_name` is `OBJECT_BULK_DECODE_FAILED_ERROR`.
"""
