from typing import NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleObjectProtocol


def raise_duplicate_argument_error(
    cls: "SimpleObjectProtocol",
    param_name: str,
) -> NoReturn:
    """Raise the error for a parameter given both positionally and by keyword.

    Args:
        cls: The composite class.
        param_name: The parameter given twice.
    """

    # 1. The class name for the message
    class_name = cls.__name__

    # 2. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_CALCULATE_DUPLICATE_ARGUMENT_ERROR",
        label=param_name,
        value=f"Positional and keyword argument for '{param_name}'",
        expected=f"Parameter '{param_name}' provided either positionally OR as a keyword",
        problem=(
            f"The parameter '{param_name}' was supplied twice when calling "
            f"'{class_name}.calculate_value': once as a positional argument and "
            f"once as a keyword argument."
        ),
        context=(
            f"During parameter processing for '{class_name}.calculate_value', "
            f"the system detected a duplicate argument definition."
        ),
        how_to_fix=(
            "Provide the parameter only once.",
            "If you prefer positional arguments, remove the keyword version.",
            "If you prefer keyword arguments, remove the positional version.",
            "Ensure that each inner element is mapped to exactly one argument.",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_duplicate_argument_error — One Parameter Given Twice

## Purpose
`calculate_value` maps each positional argument to an inner by order, so a keyword for the same
inner is ambiguous.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `OBJECT_CALCULATE_DUPLICATE_ARGUMENT_ERROR`. The fix says to give each
parameter once.
"""
