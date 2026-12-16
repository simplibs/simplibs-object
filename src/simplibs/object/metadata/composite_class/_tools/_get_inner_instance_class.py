from typing import TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike, AtomInstanceProtocol, CompositeInstanceProtocol


def _get_inner_instance_class(
    inner_meta: "SimpleMetadataLike",
    mutable: bool,
) -> "AtomInstanceProtocol | CompositeInstanceProtocol":
    """Choose the instance base class of an inner by its kind and mutability.

    Args:
        inner_meta: The metadata of the inner class.
        mutable: The composite is mutable.

    Returns:
        The atom class for a constant, the composite class for a composite.
    """

    # 1. The mutable variants
    if mutable:
        return (
            inner_meta.atom_class_mutable
            if inner_meta.is_constant
            else inner_meta.composite_class_mutable
        )

    # 2. The immutable variants
    return (
        inner_meta.atom_class_immutable
        if inner_meta.is_constant
        else inner_meta.composite_class_immutable
    )


_DESIGN_NOTES = """
# _get_inner_instance_class — Which Class for an Inner

## Purpose
Private part of `create_composite_init`: an inner is built from its own atom or composite base
class, in the same mutability as the composite around it.
"""
