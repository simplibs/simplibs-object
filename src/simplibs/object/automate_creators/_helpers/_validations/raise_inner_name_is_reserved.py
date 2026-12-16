from typing import NoReturn
from simplibs.base.exceptions import SimpleDefinitionError


def raise_inner_name_is_reserved(
    class_name: str,
    inner: type,
    name: str,
) -> NoReturn:
    """Raise the error for an inner whose name cannot be a parameter of `logic`.

    Args:
        class_name: The composite class that is being created.
        inner: The inner class.
        name: The snake_case name of the inner.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_CREATOR_INNER_NAME_RESERVED_ERROR",
        label="inners",
        expected="Inner classes whose names are free to be parameters of 'logic'",
        value=inner,
        problem=(
            f"Inner '{inner.__name__}' of '{class_name}' would be the parameter '{name}' of 'logic', "
            f"which is reserved by the framework or is a keyword of Python."
        ),
        context=(
            f"Dynamic creator for composite class '{class_name}' builds the signature of 'logic' "
            f"from the names of its inners."
        ),
        how_to_fix=(
            f"Rename the class '{inner.__name__}'.",
            "Names such as Value, Owner, Meta or Validate, and the keywords of Python (From, Class), are reserved.",
        ),
        exception=NameError,
    )


_DESIGN_NOTES = """
# raise_inner_name_is_reserved — An Inner Name the Creator Cannot Use

## Purpose
`process_logic` writes the signature of `logic` as source text from the names of the inners and compiles it
with `exec`. A keyword (`From`, `Class`) would end in a bare `SyntaxError`, so the creator refuses such a name
first, with the same set of names that the metadata check uses (`INNER_FORBIDDEN_NAMES`).

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=NameError`, so a plain `except NameError` catches it as well.
`error_name` is `OBJECT_CREATOR_INNER_NAME_RESERVED_ERROR`.
"""
