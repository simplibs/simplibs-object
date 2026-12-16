from typing import Optional, TYPE_CHECKING
from simplibs.constant.shared_api import create_value_getter, raise_locked_value_error
# Inners
from .value_helpers import create_composite_value_setter
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleMetadataLike


def create_composite_value_property(
    meta: "SimpleMetadataLike",
    *,
    mutable: bool = True,
    path: Optional[tuple[str, ...]] = None,
) -> property:
    """Create the `value` property of a composite.

    Args:
        meta: The metadata of the composite class.
        mutable: Add a working setter.
        path: Path to an inner composite; `None` for the instance itself.

    Returns:
        A property whose setter always refuses for an immutable instance, otherwise one that decomposes
        the value into the inners.
    """

    # 1. The getter, shared with the constant layer
    getter = create_value_getter(meta, path)

    # 2. The text of the property
    doc_string = (
        f"Value of type `{meta.value_type_name}`.\n\n"
        f"Getter returns the value "
        f"{'of this composition' if path is None else 'of the inner composition'}.\n"
    )

    # 3. Immutable: the setter only gives the error of the library
    if not mutable:
        def immutable_setter(self, value):
            raise_locked_value_error(value, self)

        return property(
            fget=getter,
            fset=immutable_setter,
            doc=doc_string + "The instance is immutable: assigning raises CONSTANT_VALUE_LOCKED_ERROR.",
        )

    # 4. Mutable: add the setter and its description
    setter = create_composite_value_setter(meta, path)
    doc_string += (
        "The setter decomposes the value into the inner elements, "
        "updates them and triggers an update cascade upwards."
    )

    # 5. The property with a setter
    return property(
        fget=getter,
        fset=setter,
        doc=doc_string,
    )


_DESIGN_NOTES = """
# create_composite_value_property — The `value` of a Composite

## Purpose
The twin of `create_value_property` of the constant layer: same getter, but the setter decomposes
the value into the inners.

## Immutable Means a Refusing Setter
Like the constant layer, an immutable instance gets a setter that only raises `CONSTANT_VALUE_LOCKED_ERROR`
(the text for an immutable instance), so `i.value = 3` gives the error of the library and not Python's bare
`AttributeError`. The error is also an `AttributeError`, so code that caught that one keeps working.
"""
