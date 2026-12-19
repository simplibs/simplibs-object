from copy import deepcopy
from typing import Callable, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike


def create_copy_values(
    meta: "SimpleMetadataLike",
    base_class_name: str,
) -> Callable:
    """Build `_copy_values` of a composite: the own value and, recursively, those of the inners."""

    def _copy_values(self, source, memo: dict | None) -> None:
        for inner in meta.inners:
            name = inner.meta.name_private
            getattr(self, name)._copy_values(getattr(source, name), memo)
        value = source._value
        if memo is not None:
            value = deepcopy(value, memo)
        self._value = value
        self._locked = source._locked

    _copy_values.__qualname__ = f"{base_class_name}._copy_values"
    return _copy_values

_DESIGN_NOTES = """
# create_copy_values — Copying the Tree of a Composite

## Purpose
Builds `_copy_values`, the hook that `copy` and `deepcopy` of the base layer call on a fresh instance. The
composite copies its inners first, each through its own `_copy_values`, then its own value and its lock.

## Notes
- With a `memo` (a deep copy) the value is copied through `deepcopy(value, memo)`, so a shared object stays
  shared in the copy; without it (a shallow copy) the value is taken as it is.
- The `_owner` links are not set here: the copy rebuilds them when it creates the inners.
- Both variants have it; the lock of every node is carried over.
"""
