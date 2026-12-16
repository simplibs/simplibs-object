from typing import Any, TYPE_CHECKING, Callable
from operator import attrgetter
from simplibs.constant.shared_api import raise_locked_value_error, log_value_event
# Outers
from ..._validations import raise_class_not_decomposeable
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

        if not meta.is_decomposeable:
            raise_class_not_decomposeable(meta)

        instance = get_inner(self) if get_inner is not None else self
        changed = instance._root_value_setter(value, recalculate_up=True)
        instance._recalculate_inners()

        if changed and path is None:
            log_value_event(meta.owner_class, instance._value, event="set")

    # 3. Annotate the value with the type of the composite
    setter.__annotations__ = {"value": meta.value_type, "return": None}
    return setter


_DESIGN_NOTES = """
# create_composite_value_setter — Writing a Value Into a Composite

## Purpose
The value is stored in the instance, then `_recalculate_inners` pushes it down through `_decompose`,
so the inners always agree with it. The owner is recalculated upwards by `_root_value_setter`.

## What Is Logged
As in the constant layer: only a real change, with the value that was stored (after `normalize`) and the
declared class `meta.owner_class`, not a generated instance class. A write of the value the composite
already holds logs nothing, though the inners are still recalculated.

## Refusals
A locked instance (`raise_locked_value_error`, from the constant layer) and a composite that cannot
decompose (`raise_class_not_decomposeable`) both refuse the write.
"""
