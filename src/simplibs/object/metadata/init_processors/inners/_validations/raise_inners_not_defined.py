from typing import NoReturn, TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_inners import _exception_info_for_inners
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def raise_inners_not_defined(
    owner_class: "SimpleClassLike",
) -> NoReturn:
    """Raise the error for a composite class that defines no `_inners`.

    Args:
        owner_class: The declarative class that is being defined.
    """

    # 1. The facts for the message
    class_name, context, acceptable = _exception_info_for_inners(owner_class)

    # 2. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_INNERS_NOT_DEFINED_ERROR",
        label="_inners",
        expected="Explicit '_inners' tuple",
        value=UNSET,
        problem=f"Class '{class_name}' does not define '_inners'.",
        context=context,
        how_to_fix=(
            f"Define '_inners' inside class '{class_name}'.",
            "Example:",
        ) + acceptable,
        exception=AttributeError,
    )


_DESIGN_NOTES = """
# raise_inners_not_defined — `_inners` Is Not Defined

## Purpose
A composite is defined by its inners. `SimpleObject` holds `UNSET` in `_inners`, so a class that derives from it
and writes none, and has no parent that does, reaches `process_inners` with `UNSET`. The condition is in
`process_inners`, which calls this function only for that case.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=AttributeError`, so a plain `except AttributeError`
catches it as well. `error_name` is `OBJECT_INNERS_NOT_DEFINED_ERROR`. The fix shows an example
definition.
"""
