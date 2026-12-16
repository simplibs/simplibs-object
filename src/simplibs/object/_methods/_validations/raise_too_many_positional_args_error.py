from typing import NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleObjectProtocol


def raise_too_many_positional_args_error(
    cls: "SimpleObjectProtocol",
    given_count: int,
    allowed_count: int,
) -> NoReturn:
    """Raise the error for more positional arguments than the composite has inners.

    Args:
        cls: The composite class.
        given_count: How many were given.
        allowed_count: How many the composite has inners.
    """

    # 1. The class name for the message
    class_name = cls.__name__

    # 2. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_CALCULATE_TOO_MANY_ARGS_ERROR",
        label="args",
        value=f"{given_count} positional arguments",
        expected=f"At most {allowed_count} positional arguments matching inner elements",
        problem=(
            f"The class '{class_name}' received more positional arguments than "
            f"the number of defined inner elements."
        ),
        context=(
            f"During parameter processing for '{class_name}.calculate_value', the "
            f"system detected an argument count mismatch."
        ),
        how_to_fix=(
            f"Provide no more than {allowed_count} positional arguments.",
            "If you intended to use named parameters, pass them as keyword arguments.",
            "Ensure that each positional argument corresponds to an inner element "
            "in the order defined by the class.",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_too_many_positional_args_error — More Positional Arguments Than Inners

## Purpose
Each positional argument of `calculate_value` stands for one inner, in the order of `_inners`.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `OBJECT_CALCULATE_TOO_MANY_ARGS_ERROR`. The fix says to give at most as
many as there are inners, or to use keywords.
"""
