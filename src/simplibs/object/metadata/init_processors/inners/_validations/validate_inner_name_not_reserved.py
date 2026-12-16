from typing import TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Outers
from ....._constants import INNER_FORBIDDEN_NAMES
# Inners
from ._exception_info_for_inners import _exception_info_for_inners
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_inner_name_not_reserved(
    attr_name: str,
    inner: "SimpleClassLike",
    owner_class: "SimpleClassLike",
) -> None:
    """Check that an attribute that an inner creates is not reserved by the framework.

    Args:
        attr_name: The attribute the inner creates.
        inner: The inner that creates it.
        owner_class: The declarative class that is being defined.
    """

    # 1. Quiet exit: the name is free
    if attr_name not in INNER_FORBIDDEN_NAMES:
        return

    # 2. The facts for the message
    class_name, context, acceptable = _exception_info_for_inners(owner_class)

    # 3. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_INNERS_NAME_RESERVED_ERROR",
        label="inner attribute",
        expected="Inner names that do not clash with the API of the composite instance",
        value=attr_name,
        problem=(
            f"Inner '{inner.__name__}' of '{class_name}' would create the attribute "
            f"'{attr_name}', which is reserved by the framework."
        ),
        context=context,
        how_to_fix=(
            f"Rename the class '{inner.__name__}'.",
            "Names such as Value, Owner, Meta, Validate or Normalize, and the keywords of Python (From, Class), are reserved.",
        ) + acceptable,
        exception=NameError,
    )


_DESIGN_NOTES = """
# validate_inner_name_not_reserved — A Reserved Name

## Purpose
Each inner creates three attributes on the composite instance. A name that `INNER_FORBIDDEN_NAMES` reserves
belongs to the interface of the instance, and an inner that made it would replace part of that interface.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=NameError`, so a plain `except NameError` catches it
as well. `error_name` is `OBJECT_INNERS_NAME_RESERVED_ERROR`. The fix says to rename the class that makes
the name.
"""
