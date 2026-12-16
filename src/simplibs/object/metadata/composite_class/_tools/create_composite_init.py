from typing import TYPE_CHECKING, Callable
# Inners
from ._get_inner_instance_class import _get_inner_instance_class
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike, CompositeInstanceProtocol


def create_composite_init(
    meta: "SimpleMetadataLike",
    base_class_name: str,
    *,
    mutable: bool = True,
) -> Callable:
    """Create the `__init__` of the composite class.

    Args:
        meta: The metadata of the composite class.
        base_class_name: Name of the generated class, for the qualified name.
        mutable: Build mutable inners.

    Returns:
        An `__init__` that builds every inner, links it to its owner and initializes the atom part.
    """

    # 1. The classes are resolved now, while the composite class is made (under the lock of `base`)
    inner_classes = tuple(
        (inner.meta, _get_inner_instance_class(inner.meta, mutable))
        for inner in meta.inners
    )
    atom_init = (
        meta.atom_class_mutable.__init__
        if mutable
        else meta.atom_class_immutable.__init__
    )

    # 2. The initializer
    def __init__(self: "CompositeInstanceProtocol") -> None:
        for inner_meta, inner_cls in inner_classes:
            inner_instance = object.__new__(inner_cls)
            inner_instance.__init__()
            inner_instance._owner = self
            setattr(self, inner_meta.name_private, inner_instance)
        atom_init(self)

    # 3. Give it the name of a method of the generated class
    __init__.__name__ = "__init__"
    __init__.__qualname__ = f"{base_class_name}.__init__"
    __init__.__annotations__ = {"return": None}

    # 4. The initializer
    return __init__


_DESIGN_NOTES = """
# create_composite_init — Building the Inners

## Purpose
For each inner it creates an instance without calling the creator (`object.__new__`), runs its
`__init__`, sets its `_owner` to the composite and stores it in the private slot. The atom part of
the composite (its own value) is initialized last.

## The Classes Are Resolved at Creation
The instance base classes of the inners are made on first use (`atom_class_*`, `composite_class_*`), and
the metadata accept one write only. Resolved inside `__init__`, a first creation in two threads would
race for them, outside the lock that `base` holds while it makes a class. So the classes are resolved
when the composite class is made, which runs under that lock, and `__init__` only walks the result.
"""
