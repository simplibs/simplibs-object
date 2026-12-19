from typing import Any, Callable, TYPE_CHECKING
from simplibs.constant.shared_api import write_state
# Inners
from ._validations import raise_unknown_inner_name
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike, CompositeInstanceProtocol


def create_set_inners(
    meta: "SimpleMetadataLike",
    base_class_name: str,
) -> Callable:
    """Build `set_inners` of a mutable composite: one write of several inners.

    Args:
        meta: The metadata of the composite.
        base_class_name: The class name used in `__qualname__`.
    """

    inners = {inner.meta.name_snake: inner.meta.name_private for inner in meta.inners}

    def set_inners(self: "CompositeInstanceProtocol", **values: Any) -> bool:
        """Write several inners at once; the rule of the composite sees only the final state.

        Args:
            **values: New values of direct inners, by name. `None` stands for the default.

        Returns:
            Whether anything changed.

        Raises:
            SimpleRuntimeError: An unknown name (also a `KeyError`).
            SimpleBaseError: A value is refused or a node is locked. Nothing has been stored.
        """

        # 1. Plan the writes; an unchanged inner keeps the split of its own inners
        pairs = []
        for name, value in values.items():
            if name not in inners:
                raise_unknown_inner_name(self, name, tuple(inners))
            node = getattr(self, inners[name])
            if value is None:
                value = node.meta.default
            if type(node._value) is type(value) and node._value == value:
                continue
            node._plan_down(value, pairs)

        # 2. All or nothing
        return bool(write_state(pairs))

    set_inners.__qualname__ = f"{base_class_name}.set_inners"
    return set_inners


_DESIGN_NOTES = """
# create_set_inners — Several Inners in One Write

## Purpose
A rule that binds inners together (`start < end`) can make it impossible to change them one by one.
`set_inners` writes them together, through the same two-phase write as an assignment.

## Order
Names are checked while the writes are planned (`None` becomes the default; the values are checked by `plan_state`); `write_state` then validates the
whole result and stores it. A refusal at any point leaves the instance as it was.

## Scope
Direct inners only; a composite inner takes a value that it can decompose. Mutable instances only.
An inner that already holds the value is skipped, so its own inners keep their split.
"""
