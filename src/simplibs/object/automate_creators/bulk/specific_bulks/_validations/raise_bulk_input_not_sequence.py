from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_input_not_sequence(
    value: Any,
    runner_name: str,
    expected_items_description: str,
) -> NoReturn:
    """Raise the error for a bulk input that is not a list or a tuple.

    Args:
        value: The input.
        runner_name: The runner that received it.
        expected_items_description: What the items should be, for the message.
    """

    # 1. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_INPUT_NOT_SEQUENCE_ERROR",
        label="bulk input",
        expected=f"A list or tuple of {expected_items_description}",
        value=type(value).__name__,
        problem=(
            f"Input provided to '{runner_name}' must be a sequence (list or tuple), "
            f"received type '{type(value).__name__}' instead."
        ),
        context=f"Attempted bulk creation using runner '{runner_name}'.",
        how_to_fix=(
            f"Wrap your definition elements in a list or tuple before passing them to '{runner_name}'.",
            f"Example: {runner_name}([element_1, element_2])",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_bulk_input_not_sequence — A bulk input that is not a list or a tuple

## Purpose
The runners for dicts and for a table expect a list or a tuple. They call this function for any other input.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_BULK_INPUT_NOT_SEQUENCE_ERROR`.
"""
