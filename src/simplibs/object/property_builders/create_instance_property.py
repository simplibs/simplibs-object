from typing import Any, TYPE_CHECKING
from operator import attrgetter
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleMetadataLike


def create_instance_property(
    inner_meta: "SimpleMetadataLike",
    path: tuple[str, ...],
) -> property:
    """Create the read-only property that returns an inner's instance.

    Args:
        inner_meta: The metadata of the inner class.
        path: Path from the composite to the instance, as attribute names.

    Returns:
        A property without a setter.
    """

    # 1. The accessor along the path
    get_inner_instance = attrgetter(".".join(path))

    # 2. The getter
    def getter(self) -> Any:
        return get_inner_instance(self)
    getter.__annotations__ = {"return": Any}

    # 3. The text of the property
    doc_string = (
        f"Instance of the inner element `{inner_meta.name_snake}`.\n\n"
        f"The getter returns the instance of the atom or composition stored in the "
        f"private slot `{inner_meta.name_private}`.\n"
        f"This property is read-only – assigning a new instance is not allowed."
    )

    # 4. A read-only property
    return property(
        fget=getter,
        doc=doc_string,
    )


_DESIGN_NOTES = """
# create_instance_property — The Instance of an Inner

## Purpose
`composite.name_instance` returns the whole instance of an inner, with its own `value`, `owner` and
mixins. It is read-only, so an inner cannot be replaced.
"""
