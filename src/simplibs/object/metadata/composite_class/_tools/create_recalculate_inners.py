from typing import TYPE_CHECKING, Callable
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike, CompositeInstanceProtocol


def create_recalculate_inners(
    meta: "SimpleMetadataLike",
    base_class_name: str,
) -> Callable:
    """Create `_recalculate_inners`, the method that pushes the composite's value down.

    Args:
        meta: The metadata of the composite class.
        base_class_name: Name of the generated class, for the qualified name.

    Returns:
        A method that decomposes the value and stores each part in its inner.
    """

    # 1. The method
    def _recalculate_inners(self: "CompositeInstanceProtocol") -> None:
        decomposed = self.decompose_value(self._value)
        for inner, inner_value in zip(meta.inners, decomposed):
            inner_instance = getattr(self, inner.meta.name_private)
            inner_instance._root_value_setter(inner_value, recalculate_up=False)
            if not inner.meta.is_constant:
                inner_instance._recalculate_inners()

    # 2. Give it the name of a method of the generated class
    _recalculate_inners.__name__ = "_recalculate_inners"
    _recalculate_inners.__qualname__ = f"{base_class_name}._recalculate_inners"
    _recalculate_inners.__annotations__ = {"return": None}

    # 3. The method
    return _recalculate_inners


_DESIGN_NOTES = """
# create_recalculate_inners — From the Value Down

## Purpose
The mirror of `_recalculate_self`. The value is decomposed and each inner stores its part with
`recalculate_up=False`, so the owner is not recalculated for each inner; composite inners continue
downwards.
"""
