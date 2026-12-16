from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError


def raise_creator_decompose_not_valid(
    decompose: Any,
    class_name: str,
) -> NoReturn:
    """Raise the error for a `decompose` argument that the creator cannot use as a handler.

    Args:
        decompose: What was passed as `decompose`.
        class_name: The name of the composite class that is being created.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_CREATOR_DECOMPOSE_NOT_VALID_ERROR",
        label="decompose",
        value=decompose,
        expected="A callable with one positional argument, or a function '(cls, value)'.",
        problem=f"The 'decompose' argument of the composite '{class_name}' cannot be used as a handler.",
        context=f"Dynamic creator for the composite class '{class_name}'.",
        how_to_fix=(
            "Pass a callable that takes the value of the composite and returns a tuple of the values of the inners.",
            "Short form: any callable with one positional argument, e.g. 'lambda value: (value // 3, 3)'.",
            "Full form: a function '(cls, value)', as '_decompose' of a class.",
            "A function with other parameters, a number or None cannot be used.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_creator_decompose_not_valid — The Handler Passed to the Creator Is Not Usable

## Purpose
`create_object_class` accepts `decompose` in two forms (see `process_decompose` and `read_callable_form`).
Anything else ends here, with one card that names both forms, instead of a bare `AttributeError` or a failed
dry run from the inside.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_CREATOR_DECOMPOSE_NOT_VALID_ERROR`.
"""
