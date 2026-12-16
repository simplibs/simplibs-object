from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_unsupported_source(
    source: Any,
) -> NoReturn:
    """Raise the error for a bulk input that is neither a sequence nor a string.

    Args:
        source: The input.
    """

    # 1. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_UNSUPPORTED_SOURCE_ERROR",
        label="bulk source",
        expected="A list or tuple, or a string with JSON, YAML or CSV",
        value=type(source).__name__,
        problem=(
            f"The input of 'create_simple_object_bulk' has the type '{type(source).__name__}', "
            "which is not supported."
        ),
        context="Attempted bulk creation using 'create_simple_object_bulk'.",
        how_to_fix=(
            "Pass a list or tuple of BulkCase instances, of dicts or of table rows, "
            "or a string with JSON, YAML or CSV.",
            "Example: create_simple_object_bulk('[{\"class_name\": \"MyConstant\", \"default\": 100}]')",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_bulk_unsupported_source — An Input of an Unknown Kind

## Purpose
`create_simple_object_bulk` accepts a sequence or a string. It calls this function for any other input.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_BULK_UNSUPPORTED_SOURCE_ERROR`.
"""
