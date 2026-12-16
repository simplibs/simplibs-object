from typing import TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


def _find_core_class(owner_class: "SimpleClassLike") -> type:
    """Find the nearest core class in the MRO of a class (`SimpleObject` for a composite).

    Args:
        owner_class: The composite class.

    Returns:
        The first class of the MRO that is marked `__core_class__`.
    """

    # 1. The first core class in the MRO
    return next(cls for cls in owner_class.__mro__ if cls.__dict__.get("__core_class__", False))


_DESIGN_NOTES = """
# _find_core_class — The Core Class of a Composite

## Purpose
Private part of `verify_classmethod_for_object`. It replaces a direct import of `SimpleObject`, which
would be a circular dependency.
"""
