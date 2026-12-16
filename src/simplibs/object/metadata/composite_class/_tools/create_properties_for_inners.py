from typing import TYPE_CHECKING
# Outers
from ....property_builders import create_properties_for_inner
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike


def create_properties_for_inners(
    meta: "SimpleMetadataLike",
    *,
    mutable: bool = True,
) -> dict:
    """Create the properties for all inners of a composite.

    Args:
        meta: The metadata of the composite class.
        mutable: Create the setters.

    Returns:
        One dict of all properties, to be merged into the class namespace.
    """

    # 1. Merge the properties of every inner
    return {
        k: v
        for inner in meta.inners
        for k, v in create_properties_for_inner(
            inner.meta,
            path=(),
            mutable=mutable,
        ).items()
    }


_DESIGN_NOTES = """
# create_properties_for_inners — All Properties at Once

## Purpose
Calls `create_properties_for_inner` for every direct inner, with an empty path, and merges the
results.
"""
