from typing import Any, Callable, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike, CompositeInstanceProtocol


def create_plan_down(
    meta: "SimpleMetadataLike",
    base_class_name: str,
) -> Callable:
    """Build `_plan_down` of a composite: the write of its value and of the values of its inners.

    Args:
        meta: The metadata of the composite.
        base_class_name: The class name used in `__qualname__`.
    """

    def _plan_down(self: "CompositeInstanceProtocol", value: Any, pairs: list) -> None:
        # 1. `None` stands for the default; the value itself is checked by `decompose_value`, and the pair by `plan_state`
        if value is None:
            value = meta.default
        pairs.append((self, value))
        decomposed = self.decompose_value(value)
        for inner, inner_value in zip(meta.inners, decomposed):
            getattr(self, inner.meta.name_private)._plan_down(inner_value, pairs)

    _plan_down.__qualname__ = f"{base_class_name}._plan_down"
    return _plan_down

_DESIGN_NOTES = """
# create_plan_down — Pushing a Value Down Into the Inners

## Purpose
Builds `_plan_down` of a mutable composite. It adds the write of the composite to the list of requested
writes and asks the composite to decompose the value; every inner then plans its part (an inner composite
does the same for its own inners).

## Notes
- `None` is turned into the default only. The pair is normalized by `plan_state`, so the rule of an inner
  atom runs once; a composite is also checked by `decompose_value` before its `_decompose` runs, because
  that function must never get a value the composite refuses, so its rule runs twice.
- It only plans: the writes are checked as a whole and stored by `write_state` of the constant layer.
- A composite that cannot decompose refuses here, through `decompose_value`, and nothing has been stored.
- Mutable variant only: an immutable instance takes no write.
"""
