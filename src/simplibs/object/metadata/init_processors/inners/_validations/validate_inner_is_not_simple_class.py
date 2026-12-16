from typing import TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_inners import _exception_info_for_inners
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_inner_is_not_simple_class(
    inner: "SimpleClassLike",
    owner_class: "SimpleClassLike",
) -> None:
    """Check that an inner is not `SimpleConstant` or `SimpleObject` itself.

    Args:
        inner: One item of `_inners`.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a failing definition reaches the card
    if not inner.is_core_class:
        return

    # 1.1 The facts for the message
    class_name, context, acceptable = _exception_info_for_inners(owner_class)

    # 1.2 The card
    raise SimpleDefinitionError(
        error_name="OBJECT_INNERS_INNER_IS_BASE_CLASS_ERROR",
        label="inner",
        expected="Concrete subclass of SimpleConstant or SimpleObject",
        value=inner,
        problem=f"Class '{class_name}' declares base class '{inner.__name__}' inside _inners.",
        context=context,
        how_to_fix=(
            "Use concrete subclasses, not the base framework classes.",
            "SimpleObject and SimpleConstant serve only as inheritance roots.",
            "Replace this reference with a specific subclass representing actual data.",
        ) + acceptable,
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_inner_is_not_simple_class — An Inner Is a Concrete Class

## Purpose
The base classes are inheritance roots and carry no data. They are told apart by `is_core_class`, which
needs no import of `SimpleObject` (that would be a circular import).

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `OBJECT_INNERS_INNER_IS_BASE_CLASS_ERROR`. The fix says to use a concrete
subclass.
"""
