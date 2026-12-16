from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError


def raise_inner_is_not_simple_constant_subclass(
    class_name: str,
    inner: Any,
) -> NoReturn:
    """Raise the error for an item of `inners` that is not a class of the framework.

    Args:
        class_name: The class that is being created.
        inner: The item.
    """

    # 1. The name of the item, or its representation
    inner_repr = getattr(inner, "__name__", repr(inner))

    # 2. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_CREATOR_INNER_IS_NOT_SIMPLE_CONSTANT_SUBCLASS_ERROR",
        label="inners",
        expected="A class deriving from SimpleConstant / SimpleObject base",
        value=inner_repr,
        problem=(
            f"Item '{inner_repr}' inside 'inners' tuple for class '{class_name}' "
            f"is not a valid Simple framework class subclass."
        ),
        context=(
            f"Inspecting child element blueprints to construct parameter dictionary "
            f"for composite class '{class_name}'."
        ),
        how_to_fix=(
            "Ensure every item inside the 'inners' tuple inherits from SimpleConstant or SimpleObject.",
            "Do not pass primitive types (like int, str) or instantiated objects in the 'inners' tuple.",
            "Pass blueprint classes, e.g. inners=(MyConstantClass, MySubObjectClass).",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_inner_is_not_simple_constant_subclass — An Inner That Is Not a Framework Class

## Purpose
`load_parameters_from_inners` reads the defaults of the inners of a composite that is being created from plain
arguments. It calls this function for an item that is not a subclass of `SimpleConstant`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_CREATOR_INNER_IS_NOT_SIMPLE_CONSTANT_SUBCLASS_ERROR`.
"""
