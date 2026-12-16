from typing import Protocol, runtime_checkable, TYPE_CHECKING
from simplibs.constant.protocols import AtomInstanceProtocol
# Outers
from ..classes import SimpleObjectProtocol
# Annotations
if TYPE_CHECKING:
    from . import SimpleInstanceLike


@runtime_checkable
class CompositeInstanceProtocol(
    AtomInstanceProtocol,
    SimpleObjectProtocol,
    Protocol
):
    """The shape of a composite instance: an atom with `_recalculate_self`, `_recalculate_inners` and inners."""

    def _recalculate_self(self) -> None:
        """Calculate the value from the inners and pass the change upwards."""
        ...

    def _recalculate_inners(self) -> None:
        """Push the value down into the inners."""
        ...

    def __getattr__(self, name: str) -> "SimpleInstanceLike":
        """The inner instances and their values, by name."""
        ...


_DESIGN_NOTES = """
# CompositeInstanceProtocol — The Shape of a Composite Instance

## Purpose
An atom instance that also knows its inners: it recalculates its own value from them
(`_recalculate_self`), pushes a new value down into them (`_recalculate_inners`) and gives them out by name
(`__getattr__`).

## Notes
- It is a runtime-checkable protocol and extends `AtomInstanceProtocol` and `SimpleObjectProtocol`.
"""
