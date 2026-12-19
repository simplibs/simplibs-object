from typing import Any, Callable, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike, CompositeInstanceProtocol


def create_compose(
    meta: "SimpleMetadataLike",
    base_class_name: str,
) -> Callable:
    """Build `_compose` of a composite: its value calculated from the inners as they will be.

    Args:
        meta: The metadata of the composite.
        base_class_name: The class name used in `__qualname__`.
    """

    def _compose(self: "CompositeInstanceProtocol", planned: dict) -> tuple[Any, bool]:
        values = {}
        changed = False
        for inner in meta.inners:
            node = getattr(self, inner.meta.name_private)
            change = planned.get(id(node))
            if change is None:
                values[inner.meta.name_snake] = node._value
            else:
                values[inner.meta.name_snake] = change[1]
                changed = True
        return meta.logic(**values), changed

    _compose.__qualname__ = f"{base_class_name}._compose"
    return _compose

_DESIGN_NOTES = """
# create_compose — The Value of a Composite as It Will Be

## Purpose
Builds `_compose`, which the constant layer calls while it plans a write (`plan_state`). It calculates the
value of the composite from its inners, taking for every inner the value that the write is about to give it.

## Contract
`_compose(planned)` gets the planned changes by `id` of the node and returns `(value, changed)`: the result of
`_logic` and whether any inner is among the planned changes. It stores nothing. Both variants of the
composite have it, because an immutable instance calculates its value in the same way (in `__init__`).
"""
