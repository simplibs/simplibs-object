from typing import TYPE_CHECKING, Tuple
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def _exception_info_for_inners(
    owner_class: "SimpleClassLike",
) -> Tuple[str, str, Tuple[str, ...]]:
    """Collect what the `_inners` errors share: the class name, the context and an example.

    Args:
        owner_class: The composite class.

    Returns:
        `(class_name, context, acceptable)`; the last is a tuple of text lines.
    """

    # 1. The class name
    class_name = owner_class.__name__

    # 2. The context line
    context = f"{class_name}._inners validation"

    # 3. The example of a valid definition
    acceptable = (
        "Acceptable definition:",
        f"class {class_name}(SimpleObject):",
        "    _inners = (FirstElement, SecondElement)",
    )
    return class_name, context, acceptable


_DESIGN_NOTES = """
# _exception_info_for_inners — What the `_inners` Errors Share

## Purpose
The seven errors about `_inners` show the same context and the same example. Each error has its own
`error_name`, so the helper does not return one.
"""
