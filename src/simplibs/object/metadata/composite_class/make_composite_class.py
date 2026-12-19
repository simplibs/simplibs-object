from typing import TYPE_CHECKING
# Outers
from ..._constants import COMPOSITE_RESERVED_NAMES
from ...property_builders import create_composite_value_property
# Inners
from ._tools import (
    create_composite_init,
    create_compose, create_copy_values,
    create_plan_down,
    create_properties_for_inners,
    create_set_inners,
)
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetadataLike, CompositeInstanceProtocol


def make_composite_class(
    meta: "SimpleMetadataLike",
    *,
    mutable: bool = True,
) -> "CompositeInstanceProtocol":
    """Create the base class of a composite's instances.

    Args:
        meta: The metadata of the composite class.
        mutable: Create the mutable variant.

    Returns:
        A class derived from the atom class, with a slot and properties for every inner.
    """

    # 1. The name of the generated class
    base_class_name = (
        f"{meta.class_name}CompositeMutableBase"
        if mutable
        else f"{meta.class_name}CompositeImmutableBase"
    )

    # 2. Its parent: the atom class of the same mutability
    base_class = meta.atom_class_mutable if mutable else meta.atom_class_immutable
    class_parents = (base_class,)

    # 3. The names the inners create
    inner_names = frozenset(
        name
        for inner in meta.inners
        for name in (
            inner.meta.name_snake,
            f"{inner.meta.name_snake}_instance",
            inner.meta.name_private,
        )
    )

    # 4. Its namespace
    class_dict = {
        "__metadata__": meta,
        "__doc__": f"Composite structural instance object tracking {meta.class_name}",
        "__instantiable__": True,
        "__reserved_names__": COMPOSITE_RESERVED_NAMES | inner_names,
        "__slots__": tuple(inner.meta.name_private for inner in meta.inners),
        "__init__": create_composite_init(meta, base_class_name, mutable=mutable),
        "value": create_composite_value_property(meta, mutable=mutable),
    }

    # 5. The properties of the inners
    class_dict |= create_properties_for_inners(meta, mutable=mutable)

    # 6. Both variants calculate their value from the inners; only a mutable one is written
    class_dict["_compose"] = create_compose(meta, base_class_name)
    class_dict["_copy_values"] = create_copy_values(meta, base_class_name)
    if mutable:
        class_dict["_plan_down"] = create_plan_down(meta, base_class_name)
        class_dict["set_inners"] = create_set_inners(meta, base_class_name)

    # 7. Create the class
    composite_class = type(base_class_name, class_parents, class_dict)
    composite_class: "CompositeInstanceProtocol"
    return composite_class


_DESIGN_NOTES = """
# make_composite_class — The Base of a Composite's Instances

## Purpose
The twin of `make_atom_class`: the composite is an atom (it has its own value) plus one slot, one
value property and one instance property for each inner.

## Namespace

| Key | Holds |
| :-- | :---- |
| `__metadata__` | The metadata of the composite class |
| `__instantiable__` | `True`: a runtime class |
| `__reserved_names__` | `COMPOSITE_RESERVED_NAMES` plus the names the inners create |
| `__slots__` | One private slot per inner |
| `__init__`, `value` | From `create_composite_init` and `create_composite_value_property` |
| inner properties | From `create_properties_for_inners` |
| `_compose`, `_copy_values` | Both variants |
| `_plan_down`, `set_inners` | Mutable variant only |
"""
