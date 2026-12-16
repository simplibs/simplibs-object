from typing import TYPE_CHECKING, Any
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_inners import _exception_info_for_inners
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_inners_is_tuple(
    inners: Any,
    owner_class: "SimpleClassLike",
) -> None:
    """Check that `_inners` is a tuple.

    Args:
        inners: What `_inners` holds.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a failing definition reaches the card
    if isinstance(inners, tuple):
        return

    # 1.1 The facts for the message
    class_name, context, acceptable = _exception_info_for_inners(owner_class)

    # 1.2 The card
    raise SimpleDefinitionError(
        error_name="OBJECT_INNERS_NOT_TUPLE_ERROR",
        label="_inners",
        expected="Tuple of SimpleConstant / SimpleObject subclasses",
        value=inners,
        problem=f"Class '{class_name}' defines '_inners' using an invalid type.",
        context=context,
        how_to_fix=(
            "Define '_inners' as a tuple.",
            "Example: _inners = (ElementA, ElementB)",
            "Single element requires a trailing comma: (ElementA,)",
        ) + acceptable,
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_inners_is_tuple — `_inners` Is a Tuple

## Purpose
The order of the inners is the order of the parameters of `_logic`, so an ordered, immutable
container is required.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `OBJECT_INNERS_NOT_TUPLE_ERROR`. The fix shows the one-element tuple.
"""
