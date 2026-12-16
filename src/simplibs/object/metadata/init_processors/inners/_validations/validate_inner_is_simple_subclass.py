from typing import TYPE_CHECKING
from simplibs.constant import SimpleConstant
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_inners import _exception_info_for_inners
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_inner_is_simple_subclass(
    inner: "SimpleClassLike",
    owner_class: "SimpleClassLike",
) -> None:
    """Check that one inner derives from `SimpleConstant`.

    Args:
        inner: One item of `_inners`.
        owner_class: The declarative class that is being defined.
    """

    inner: type

    # 1. Only a failing definition reaches the card
    if issubclass(inner, SimpleConstant):
        return

    # 1.1 The facts for the message
    class_name, context, acceptable = _exception_info_for_inners(owner_class)

    # 1.2 The card
    raise SimpleDefinitionError(
        error_name="OBJECT_INNERS_INNER_NOT_CONSTANT_SUBCLASS_ERROR",
        label="inner",
        expected="Subclass of SimpleConstant or SimpleObject",
        value=inner,
        problem=f"Inner element '{inner}' does not inherit from SimpleConstant.",
        context=context,
        how_to_fix=(
            "Ensure the class inherits from SimpleConstant or SimpleObject.",
            "Verify the inheritance tree of the failing class.",
            "Check that you imported the correct class definition.",
        ) + acceptable,
        exception=TypeError,
    )


_DESIGN_NOTES = """
# validate_inner_is_simple_subclass — An Inner Derives From SimpleConstant

## Purpose
`SimpleObject` derives from `SimpleConstant`, so one check covers both kinds of inner.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `OBJECT_INNERS_INNER_NOT_CONSTANT_SUBCLASS_ERROR`. The fix says to derive
the class from `SimpleConstant` or `SimpleObject`.
"""
