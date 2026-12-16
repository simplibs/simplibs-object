from typing import TYPE_CHECKING, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.shared_api import exception_info_for_default
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def raise_default_is_defined_in_composition(
    owner_class: "SimpleClassLike",
) -> NoReturn:
    """Raise the error for a composite class that defines `_default`.

    Args:
        owner_class: The declarative class that is being defined.
    """

    # 1. The facts for the message
    class_name, context = exception_info_for_default(owner_class)

    # 2. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_DEFAULT_DEFINED_IN_COMPOSITION_ERROR",
        label="_default",
        problem=f"The composite class '{class_name}' defines '_default', which is forbidden.",
        expected="A composite class without '_default'.",
        how_to_fix=(
            "Remove '_default' from the class definition.",
            "Composite objects compute their value via '_inners' and '_logic'.",
            "If this class is meant to be a constant, remove '_inners' and '_logic'.",
        ),
        context=context,
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_default_is_defined_in_composition — A Composite Has No `_default`

## Purpose
A composite computes its default from its inners through `_logic`, so its own `_default` is
forbidden.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `OBJECT_DEFAULT_DEFINED_IN_COMPOSITION_ERROR`. The fix says to remove
`_default`, or to remove `_inners` and `_logic` if the class is meant to be a constant.
"""
