from typing import TYPE_CHECKING, Callable
from simplibs.sentinels import UNSET
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike, CompositeInstanceProtocol


def create_recalculate_self(
    meta: "SimpleMetadataLike",
    base_class_name: str,
) -> Callable:
    """Create `_recalculate_self`, the method that recomputes the composite from its inners.

    Args:
        meta: The metadata of the composite class.
        base_class_name: Name of the generated class, for the qualified name.

    Returns:
        A method that calculates the value from the inners and passes the change upwards.
    """

    # 1. The method
    def _recalculate_self(self: "CompositeInstanceProtocol") -> None:
        current_values = {
            inner.meta.name_snake: getattr(self, inner.meta.name_private).value
            for inner in meta.inners
        }
        new_value = self.calculate_value(**current_values)
        try:
            if self._value == new_value:
                return
        except Exception:
            pass
        self._value = new_value
        if self._owner is not UNSET:
            self._owner._recalculate_self()

    # 2. Give it the name of a method of the generated class
    _recalculate_self.__name__ = "_recalculate_self"
    _recalculate_self.__qualname__ = f"{base_class_name}._recalculate_self"
    _recalculate_self.__annotations__ = {"return": None}

    # 3. The method
    return _recalculate_self


_DESIGN_NOTES = """
# create_recalculate_self — From the Inners Up

## Purpose
Calculates the value through `calculate_value`, stores it, and asks the owner to recalculate in its
turn, so a change of an inner reaches the root. An unchanged value stops the cascade.

## Equality Check
The comparison can fail for exotic types; the value is then stored and the change goes on.

## The Owner Is Tested Against `UNSET`
The owner is an object with a truth value of its own (a mixin may define `__bool__` or `__len__`), so
`if self._owner` could stop the cascade at an owner that is merely falsy. `is not UNSET` asks only
whether there is an owner.

## The Result Is Trusted
The value that `_logic` returns is stored as it is: `_type` and `_validate` guard the assignment of a
value, not a calculation. Refusing a calculated value in the middle of a cascade would leave the tree
half updated.
"""
