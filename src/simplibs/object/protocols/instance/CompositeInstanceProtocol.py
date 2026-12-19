from typing import Protocol, Any, TYPE_CHECKING
from simplibs.constant.protocols import AtomInstanceProtocol
# Outers
from ..classes import SimpleObjectMembersProtocol
# Annotations
if TYPE_CHECKING:
    from . import SimpleInstanceLike


class CompositeInstanceProtocol(
    AtomInstanceProtocol,
    SimpleObjectMembersProtocol,
    Protocol
):
    """The shape of a composite instance: an atom with `_compose` and inners."""

    # For static typing only, as the protocol of an atom
    _is_runtime_protocol = False

    def _compose(self, planned: dict) -> tuple:
        """Calculate the value from the inners as planned and tell whether an inner changes."""
        ...

    def set_inners(self, **values: Any) -> bool:
        """Write several direct inners at once; the rule sees only the final state. Mutable variant only."""
        ...

    def __getattr__(self, name: str) -> "SimpleInstanceLike":
        """The inner instances and their values, by name."""
        ...


_DESIGN_NOTES = """
# CompositeInstanceProtocol — The Shape of a Composite Instance

## Purpose
An atom instance that also knows its inners: it calculates its own value from them as they will be
(`_compose`), writes several of them in one step (`set_inners`) and gives them out by name
(`__getattr__`). The push of a value down into the inners (`_plan_down`) is declared by
`AtomInstanceProtocol`, as the atom has it too.

## Notes
- It extends `AtomInstanceProtocol` and `SimpleObjectMembersProtocol`. It is for static typing only: the
  atom protocol is not checkable at run time, and `isinstance` with this one raises `TypeError`.
- `set_inners` exists on the mutable variant only, like `_plan_down`; code that calls it checks
  `_is_mutable` first.
"""
