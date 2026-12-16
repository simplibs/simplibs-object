from typing import TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_inners import _exception_info_for_inners
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_inner_name_not_claimed(
    attr_name: str,
    inner: "SimpleClassLike",
    claimed: dict[str, "SimpleClassLike"],
    owner_class: "SimpleClassLike",
) -> None:
    """Check that no sibling creates the same attribute.

    Args:
        attr_name: The attribute the inner creates.
        inner: The inner that creates it.
        claimed: The attributes the earlier siblings create, with the inner that creates each.
        owner_class: The declarative class that is being defined.
    """

    # 1. Quiet exit: no sibling has the name
    if attr_name not in claimed:
        return

    # 2. The facts for the message
    class_name, context, acceptable = _exception_info_for_inners(owner_class)

    # 3. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_INNERS_NAME_COLLISION_ERROR",
        label="inner attribute",
        expected="Unique names of the direct inner components",
        value=attr_name,
        problem=(
            f"Inners '{claimed[attr_name].__name__}' and '{inner.__name__}' of "
            f"'{class_name}' both produce the attribute '{attr_name}'."
        ),
        context=context,
        how_to_fix=(
            f"Rename one of '{claimed[attr_name].__name__}' / '{inner.__name__}'.",
            "Ensure you did not register the same class twice.",
            "Direct inners must differ in name_snake and in name_snake + '_instance'.",
        ) + acceptable,
        exception=NameError,
    )


_DESIGN_NOTES = """
# validate_inner_name_not_claimed — Two Inners, One Attribute

## Purpose
Two direct inners may not create the same attribute, because the property of the second would replace the
property of the first. The same class registered twice is one case; a class and the `_instance` of another is
the other (`Item` makes `item_instance`, and so does the value of `ItemInstance`).

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=NameError`, so a plain `except NameError` catches it
as well. `error_name` is `OBJECT_INNERS_NAME_COLLISION_ERROR`. The fix says to rename one of the two classes.
"""
