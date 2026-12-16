from typing import TYPE_CHECKING
from simplibs.constant.shared_api import create_value_property
# Inners
from .create_composite_value_property import create_composite_value_property
from .create_instance_property import create_instance_property
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleMetadataLike, PathTuple


def create_properties_for_inner(
    inner_meta: "SimpleMetadataLike",
    path: "PathTuple | ()" = (),
    *,
    mutable: bool = True,
) -> dict[str, property]:
    """Create the two properties that one inner adds to a composite.

    Args:
        inner_meta: The metadata of the inner class.
        path: The path to the inner's parent, as attribute names.
        mutable: Create the setter of the value property.

    Returns:
        A dict `{name_snake: value property, name_snake_instance: instance property}`.
    """

    # 1. The result, the name and the path of the instance
    property_dict = {}
    name_snake = inner_meta.name_snake
    instance_path = path + (inner_meta.name_private,)

    # 2. The value property: a constant or a composite
    if inner_meta.is_constant:
        value_property = create_value_property(
            inner_meta,
            mutable=mutable,
            path=instance_path,
        )
    else:
        value_property = create_composite_value_property(
            inner_meta,
            mutable=mutable,
            path=instance_path,
        )

    # 3. The instance property
    instance_property = create_instance_property(
        inner_meta,
        instance_path,
    )

    # 4. Both properties
    property_dict[name_snake] = value_property
    property_dict[f"{name_snake}_instance"] = instance_property
    return property_dict


_DESIGN_NOTES = """
# create_properties_for_inner — The Properties of One Inner

## Purpose
Builds `name` and `name_instance` for one inner. It is shared with `simplibs-mixins`, so its path is
not changed.

## Used by simplibs-mixins
`create_properties_for_inner` is imported by `simplibs-mixins`.
"""
