from typing import Any, TYPE_CHECKING, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.shared_api import exception_info_for_classmethod
# Annotations
if TYPE_CHECKING:
    from ......protocols import SimpleClassLike


def raise_decompose_invalid_item_type(
    value: Any,
    inner: "SimpleClassLike",
    inners: tuple["SimpleClassLike", ...],
    owner_class: "SimpleClassLike",
) -> NoReturn:
    """Raise the error for a returned item that does not have the type of its inner.

    Args:
        value: The returned item.
        inner: The inner; its metadata knows the type and how to write it.
        inners: All inners, for the example.
        owner_class: The composite class.
    """

    # 1. The facts for the message
    class_name, method_name, context = exception_info_for_classmethod(owner_class, "_decompose")
    meta = inner.meta
    expected_type_name = meta.value_type_name
    inner_defaults = tuple(repr(i.meta.default) for i in inners)
    inner_names = tuple(i.meta.name_snake for i in inners)

    # 2. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_DECOMPOSE_ITEM_TYPE_ERROR",
        label="_decompose item",
        value=value,
        expected=expected_type_name,
        problem=f"Item '{meta.name_snake}' does not match its expected type.",
        context=context,
        how_to_fix=(
            f"Ensure that '{meta.name_snake}' is computed as an instance of '{expected_type_name}'.",
            f"Received type: '{type(value).__name__}'.",
            "Verify that the returned tuple preserves the exact order defined in '_inners'.",
            f"Expected order: {', '.join(inner_names)}.",
            "Example based on default values:",
            f"    return ({', '.join(inner_defaults)})",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_decompose_invalid_item_type — An Item of the Wrong Type

## Purpose
An item of the dry run of `_decompose` has to be of the type of its inner. The condition is
in `verify_decompose_outcome`, which calls this function when an item has another type (also when it equals the
default of the inner, such as `0` for a float inner).

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `OBJECT_DECOMPOSE_ITEM_TYPE_ERROR`. The fix repeats the expected order and
shows an example.

## The Name of the Type
It is `meta.value_type_name`, which the constant layer writes for every kind of type. Reading `__name__` of the type
is not enough: since Python 3.14 `int | float` has the name `Union`, and the card would say that a `Union` was expected.
"""
