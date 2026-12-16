from typing import Protocol, runtime_checkable, TYPE_CHECKING, Callable
from simplibs.constant.protocols import SimpleConstantMetadataProtocol
# Annotations
if TYPE_CHECKING:
    from ..instance import CompositeInstanceProtocol
    from ..alias_typings import NamesTuple, InnersMap, InnersTuple


@runtime_checkable
class SimpleObjectMetadataProtocol(
    SimpleConstantMetadataProtocol,
    Protocol
):
    """The shape of the metadata of a composite class.

    Attributes:
        inners: The inner classes.
        logic: The verified `_logic` classmethod.
        decompose: The verified `_decompose` classmethod, or `UNSET`.
        inners_params_name: The inner names, in order.
        inners_map: The inner classes by name.
        is_decomposeable: A value can be assigned to the composite.
        names_unique: All node names in the tree are unique.
    """

    inners: "InnersTuple"
    logic: Callable
    decompose: Callable
    inners_params_name: "NamesTuple"
    inners_map: "InnersMap"
    is_decomposeable: bool
    names_unique: bool
    _composite_class_mutable: "CompositeInstanceProtocol"
    _composite_class_immutable: "CompositeInstanceProtocol"

    @property
    def composite_class_mutable(self) -> "CompositeInstanceProtocol":
        """The composite base class of mutable instances."""
        ...

    @property
    def composite_class_immutable(self) -> "CompositeInstanceProtocol":
        """The composite base class of immutable instances."""
        ...


_DESIGN_NOTES = """
# SimpleObjectMetadataProtocol — The Shape of the Metadata of a Composite Class

## Purpose
What `meta` of a composite class holds besides the metadata of a constant: the inners and their names, the
verified `_logic` and `_decompose`, whether a value can be assigned (`is_decomposeable`), whether the names
in the tree are unique, and the two instance base classes (mutable and immutable).

## Notes
- It is a runtime-checkable protocol and extends `SimpleConstantMetadataProtocol`.
"""
