from typing import Any, TYPE_CHECKING, Callable
from operator import attrgetter
from simplibs.constant.shared_api import raise_locked_value_error, write_value
# Outers
from ..._validations import raise_class_not_decomposable
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetadataLike, SimpleInstanceLike, PathTuple


def create_composite_value_setter(
    meta: "SimpleMetadataLike",
    path: "PathTuple | None" = None,
) -> Callable:
    """Create the setter of a composite's `value` property.

    Args:
        meta: The metadata of the composite class.
        path: Path to an inner composite; `None` for the instance itself.

    Returns:
        A function that checks the lock, decomposes the value and recalculates the inners.
    """

    # 1. The accessor of the inner instance, or `None`
    get_inner = attrgetter(".".join(path)) if path is not None else None

    # 2. The setter: lock, decomposability, store, recalculate inners, log
    def setter(self: "SimpleInstanceLike", value: Any) -> None:
        if self._locked:
            raise_locked_value_error(value, self)

        if not meta.is_decomposable:
            raise_class_not_decomposable(meta)

        instance = get_inner(self) if get_inner is not None else self
        write_value(instance, value)

    setter.__annotations__ = {"value": meta.value_type, "return": None}
    return setter


_DESIGN_NOTES = """
# create_composite_value_setter — Writing a Value Into a Composite

## Purpose
The write goes through `write_value`: the value is decomposed into the inners and the owners are
recalculated; everything is checked first and stored only when all of it passes.

## What Is Logged
As in the constant layer: only a real change, with the value that was stored (after `normalize`) and the
declared class `meta.owner_class`, not a generated instance class. A write of the value the composite
already holds logs nothing, though the inners are still recalculated.

## Refusals
A locked instance (`raise_locked_value_error`, from the constant layer) and a composite that cannot
decompose (`raise_class_not_decomposable`) both refuse the write.
"""
