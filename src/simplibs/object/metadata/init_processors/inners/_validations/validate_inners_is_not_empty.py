from typing import TYPE_CHECKING, Any
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_inners import _exception_info_for_inners
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_inners_is_not_empty(
    inners: Any,
    owner_class: "SimpleClassLike",
) -> None:
    """Check that `_inners` is not an empty tuple.

    Args:
        inners: What `_inners` holds.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a failing definition reaches the card
    if not (isinstance(inners, tuple) and not inners):
        return

    # 1.1 The facts for the message
    class_name, context, acceptable = _exception_info_for_inners(owner_class)

    # 1.2 The card
    raise SimpleDefinitionError(
        error_name="OBJECT_INNERS_EMPTY_ERROR",
        label="_inners",
        expected="Non-empty tuple of SimpleConstant / SimpleObject subclasses",
        value=inners,
        problem=f"Class '{class_name}' defines '_inners' as an empty tuple.",
        context=context,
        how_to_fix=(
            "Remove '_inners' entirely if the class has no inner components.",
            "If this is a composition, define at least one inner element.",
        ) + acceptable,
        exception=ValueError,
    )


_DESIGN_NOTES = """
# validate_inners_is_not_empty — `_inners` Is Not Empty

## Purpose
A composite has at least one inner; a class with none is a constant.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `OBJECT_INNERS_EMPTY_ERROR`. The fix says to remove `_inners` or to add
an inner.
"""
