from typing import NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleObjectProtocol


def raise_unknown_parameter_error(
    cls: "SimpleObjectProtocol",
    unknown_params: list[str],
) -> NoReturn:
    """Raise the error for keyword arguments that match no inner.

    Args:
        cls: The composite class.
        unknown_params: The names that were left over.
    """

    # 1. The facts for the message
    class_name = cls.__name__
    formatted = ", ".join(f"'{p}'" for p in unknown_params)

    # 2. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR",
        label="kwargs",
        value=formatted,
        expected="Only parameters matching the inner elements of the composite",
        problem=(
            f"The class '{class_name}' does not define the following parameters: "
            f"{formatted}."
        ),
        context=(
            f"During parameter processing for '{class_name}.calculate_value', "
            f"the system detected keyword arguments that do not correspond to "
            f"any inner element."
        ),
        how_to_fix=(
            "Remove the unknown keyword arguments.",
            "Ensure that each keyword argument matches the name of an inner element.",
            "Check the '_inners' definition of the class to see the valid parameter names.",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_unknown_parameter_error — A Keyword That Matches No Inner

## Purpose
Keywords of `calculate_value` are the names of the inners (`name_snake`).

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR`. The fix says to remove them or
to check `_inners` for the valid names.
"""
