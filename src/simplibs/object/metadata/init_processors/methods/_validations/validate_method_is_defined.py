from typing import TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_method_is_defined(
    method_name: str,
    owner_class: "SimpleClassLike",
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the class itself defines the method.

    Args:
        method_name: Name of the method (`_logic`, `_decompose` or `_validate`).
        owner_class: The composite class that is being defined.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Only a missing method reaches the card
    if method_name in owner_class.__dict__:
        return

    # 1.1 The facts for the message
    class_name, _, context = exception_info

    # 1.2 The card
    raise SimpleDefinitionError(
        error_name="OBJECT_METHOD_NOT_DEFINED_ERROR",
        label="_method",
        value=method_name,
        problem=f"Class '{class_name}' does not define this method.",
        expected=f"Method '{method_name}' must be declared in class '{class_name}'.",
        how_to_fix=(
            f"Add '{method_name}' directly to the class definition.",
            "Decorate it with '@classmethod'.",
            "Ensure its parameters match the expected signature.",
        ) + expected_structure,
        context=context,
        exception=AttributeError,
    )


_DESIGN_NOTES = """
# validate_method_is_defined — The Method Is Declared in the Class

## Purpose
The method has to be in the class's own `__dict__`, not only inherited. The constant layer has no such
check: `SimpleConstant` always defines its methods. A composite is different: a direct child of `SimpleObject`
that does not write `_logic` would otherwise get the placeholder of the core class.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=AttributeError`, so a plain `except AttributeError`
catches it as well. `error_name` is `OBJECT_METHOD_NOT_DEFINED_ERROR`. The fix shows the expected
structure.
"""
