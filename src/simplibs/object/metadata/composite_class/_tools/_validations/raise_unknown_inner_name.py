from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_unknown_inner_name(instance: Any, name: str, names: tuple) -> NoReturn:
    """Raise the error for a name that `set_inners` does not know.

    Args:
        instance: The composite instance.
        name: The unknown name.
        names: The names of the direct inners.
    """

    raise SimpleRuntimeError(
        error_name="OBJECT_UNKNOWN_INNER_NAME_ERROR",
        label="set_inners name",
        expected=f"One of the inners: {', '.join(names)}.",
        value=name,
        problem="The composite has no direct inner of this name. Nothing was changed.",
        context=f"`set_inners` of instance '{type(instance).__name__}'.",
        how_to_fix=("Use the name of a direct inner.",),
        exception=KeyError,
    )


_DESIGN_NOTES = """
# raise_unknown_inner_name — A Name That Is No Inner

## Purpose
`set_inners` raises it for a typo or for a name of a nested inner.
"""
