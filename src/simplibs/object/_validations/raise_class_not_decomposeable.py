from typing import TYPE_CHECKING, NoReturn
from simplibs.sentinels import UNSET
from simplibs.base.exceptions import SimpleRuntimeError
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleMetadataLike


def raise_class_not_decomposeable(
    meta: "SimpleMetadataLike",
) -> NoReturn:
    """Raise the error for a value assigned to a composite that cannot decompose it.

    Args:
        meta: The metadata of the composite class.
    """

    # 1. The facts for the message
    class_name = meta.class_name
    has_decompose = meta.decompose is not None and meta.decompose is not UNSET
    offenders = [
        inner for inner in meta.inners
        if not inner.meta.is_constant and not inner.meta.is_decomposeable
    ]
    offender_names = ", ".join(o.meta.class_name for o in offenders) or "None"

    # 2. The reason: no method, or an inner that cannot decompose
    if not has_decompose:
        reason = (
            f"Composite '{class_name}' does not define a method for decomposing values."
        )
    else:
        reason = (
            f"Composite '{class_name}' defines a decomposition method, "
            f"but some of its inner composite elements cannot be decomposed."
        )

    # 3. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_COMPOSITE_NOT_DECOMPOSEABLE_ERROR",
        label="_decompose",
        expected="A composite that supports direct value assignment",
        value=class_name,
        problem=f"Direct assignment of a value to composite '{class_name}' is not possible. ",
        context=(
            f"{reason} "
            f"Inner non-decomposable elements: {offender_names}."
        ),
        how_to_fix=(
            "This composite cannot accept a value directly because it cannot decompose "
            "the provided value into its inner elements.",
            "You can still modify the composite by changing its constant inner values, "
            "which will update the composite from the bottom up.",
            "If the composite is intentionally non-decomposable, this behavior is expected."
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_class_not_decomposeable — A Value Cannot Be Assigned to This Composite

## Purpose
A composite accepts a value only if it has a `_decompose` method and every inner composite can
decompose as well. The setter and `decompose_value` call it when that is not so.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `OBJECT_COMPOSITE_NOT_DECOMPOSEABLE_ERROR`. The fix says that the composite
can still be changed through its constant inners, which update it from the bottom up.
"""
