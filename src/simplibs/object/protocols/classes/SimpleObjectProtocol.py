from typing import Protocol, Any, runtime_checkable, TYPE_CHECKING
from simplibs.constant.protocols import SimpleConstantProtocol, SimpleConstantMembersProtocol
# Outers
from ..methods import LogicSignature, P, R
# Annotations
if TYPE_CHECKING:
    from ..metadata import SimpleMetadataLike
    from ..alias_typings import InnersTuple


class SimpleObjectMembersProtocol(
    SimpleConstantMembersProtocol,
    Protocol
):
    """The members of `SimpleObjectProtocol` that an instance has too, without the call of the class."""

    meta: "SimpleMetadataLike"

    _inners: "InnersTuple"

    @classmethod
    def _logic(
        cls,
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> R:
        """Calculate the value from the inners' values."""
        ...

    @classmethod
    def _decompose(cls, value: Any) -> Any:
        """Split a value into one item per inner."""
        ...

    @classmethod
    def calculate_value(
        cls: LogicSignature[P, R],
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> R:
        """Calculate the value from the inners' values."""
        ...

    @classmethod
    def decompose_value(cls, value: Any) -> Any:
        """Split a value into the values of the inners."""
        ...

    __mro__: Any


@runtime_checkable
class SimpleObjectProtocol(
    SimpleObjectMembersProtocol,
    SimpleConstantProtocol,
    Protocol
):
    """The shape of a composite class: `_inners`, `_logic`, `_decompose` and the two methods.

    Attributes:
        _inners: The inner classes.
        __mro__: The method resolution order.
        meta: The metadata of the class.
    """


_DESIGN_NOTES = """
# SimpleObjectProtocol — The Shape of a Composite Class

## Purpose
What a class built from inner classes looks like from outside: the inners, the two classmethods that connect
them to the value (`_logic` and `_decompose`), the two public ones that call them (`calculate_value` and
`decompose_value`), and the metadata. It extends `SimpleConstantProtocol` of the constant layer.

## Notes
- It is a runtime-checkable protocol, so `isinstance` tells whether an object has these members.
- `SimpleClassLike` is its alias for the functions of this library.
"""
