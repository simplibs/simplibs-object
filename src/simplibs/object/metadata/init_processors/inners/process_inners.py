from typing import TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.constant import SimpleConstant
# Inners
from ._validations import (
    raise_inners_not_defined,
    validate_inners_is_not_empty,
    validate_inners_is_tuple,
    validate_inner_is_simple_subclass,
    validate_inner_is_not_simple_class,
    validate_inner_is_class,
)
from .verify_siblings_names import verify_siblings_names
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


def process_inners(
    owner_class: "SimpleClassLike",
) -> tuple["SimpleClassLike", ...]:
    """Read and check the `_inners` of a composite class.

    Args:
        owner_class: The composite class.

    Returns:
        The inners as a tuple; for an inherited `_inners` the parent's tuple, unchecked.
    """

    # 1. What the class declares or inherits
    raw_inners = getattr(owner_class, "_inners")

    # 2. Defined nowhere: `SimpleObject` holds `UNSET`
    if raw_inners is UNSET:
        raise_inners_not_defined(owner_class)

    # 3. Inherited: already checked with the parent
    if "_inners" not in owner_class.__dict__:
        return raw_inners

    # 4. Fast path: a non-empty tuple; the checks run only when it is not
    if not isinstance(raw_inners, tuple) or not raw_inners:
        validate_inners_is_tuple(raw_inners, owner_class)
        validate_inners_is_not_empty(raw_inners, owner_class)

    # 5. Every inner is a concrete subclass of SimpleConstant
    for inner in raw_inners:
        if (
            not isinstance(inner, type)
            or not issubclass(inner, SimpleConstant)
            or inner.is_core_class
        ):
            validate_inner_is_class(inner, raw_inners, owner_class)
            validate_inner_is_simple_subclass(inner, owner_class)
            validate_inner_is_not_simple_class(inner, owner_class)

    # 6. The names of the siblings
    verify_siblings_names(raw_inners, owner_class)
    return raw_inners


_DESIGN_NOTES = """
# process_inners — The Inners of a Composite

## Purpose
Checks `_inners` when the class is written: a non-empty tuple of concrete subclasses of
`SimpleConstant` (or `SimpleObject`) whose names do not clash.

## Defined Nowhere
`SimpleObject` holds `UNSET` in `_inners`, so a class that writes none and has no parent that does gets
`UNSET`. That is checked first, before the inherited value is passed on, and ends in
`raise_inners_not_defined` instead of a plain Python error later.

## Inherited `_inners`
A subclass that does not write `_inners` gets its parent's, which was checked with the parent.

## Fast Path
A non-empty tuple is the normal case, so one condition guards the two checks of the tuple; the checks of one
inner run only when a plain condition says it is not a valid concrete subclass.

## The Base Classes
`SimpleConstant` and `SimpleObject` are told apart by `is_core_class`, so this module does not import
`SimpleObject`, which would be a circular import (the module is loaded before `SimpleObject` is defined).
"""
