from typing import TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_inners import _exception_info_for_inners
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_inner_is_class(
    inner: "SimpleClassLike",
    inners: tuple["SimpleClassLike", ...],
    owner_class: "SimpleClassLike",
) -> None:
    """Check that one inner is a class.

    Args:
        inner: One item of `_inners`.
        inners: The whole tuple, for the message.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a failing definition reaches the card
    if isinstance(inner, type):
        return

    # 1.1 The facts for the message
    class_name, context, acceptable = _exception_info_for_inners(owner_class)

    # 1.2 The card
    raise SimpleDefinitionError(
        error_name="OBJECT_INNERS_INNER_NOT_CLASS_ERROR",
        label="inner",
        expected="Class inheriting from SimpleConstant or SimpleObject",
        value=inner,
        problem=f"Inner element '{inner}' inside '{inners}' is not a class.",
        context=context,
        how_to_fix=(
            "Use class references, not instances.",
            "Example: MyElement, not MyElement().",
            "Ensure the item is not a string or primitive value.",
        ) + acceptable,
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_inner_is_class — An Inner Is a Class

## Purpose
It runs before the subclass check, because `issubclass` fails for a non-class.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `OBJECT_INNERS_INNER_NOT_CLASS_ERROR`. The fix says to use class
references, not instances.
"""
