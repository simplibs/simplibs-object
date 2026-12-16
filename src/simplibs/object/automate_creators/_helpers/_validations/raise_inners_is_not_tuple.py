from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError


def raise_inners_is_not_tuple(
    class_name: str,
    inners: Any,
) -> NoReturn:
    """Raise the error for `inners` of a creator that is not a tuple.

    Args:
        class_name: The class that is being created.
        inners: What was passed as `inners`.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_CREATOR_INNERS_IS_NOT_TUPLE_ERROR",
        label="inners",
        expected="A tuple containing SimpleConstant subclasses",
        value=type(inners).__name__,
        problem=(
            f"Provided 'inners' argument for composite class '{class_name}' is not a tuple instance. "
            f"Received type '{type(inners).__name__}' instead."
        ),
        context=(
            f"Attempted to inspect child component blueprints for class '{class_name}', "
            f"but container validation failed."
        ),
        how_to_fix=(
            "Wrap inner component classes inside a tuple container, e.g. inners=(FirstInner, SecondInner).",
            "Do not pass lists, sets, or single untupled class references directly.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_inners_is_not_tuple — `inners` of a Creator Is Not a Tuple

## Purpose
`load_parameters_from_inners` reads the inners of a composite that is being created from plain arguments. It
calls this function when `inners` is not a tuple.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_CREATOR_INNERS_IS_NOT_TUPLE_ERROR`.
"""
