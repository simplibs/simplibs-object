from typing import Any, TYPE_CHECKING
# Inners
from ._validations import (
    raise_decompose_invalid_item_type,
    raise_decompose_invalid_outcome_length,
)
# Annotations
if TYPE_CHECKING:
    from .....protocols import ClassMethodProtocol, SimpleClassLike


def verify_decompose_outcome(
    calculate_default: tuple[Any, ...],
    owner_class: "SimpleClassLike",
    bound_method: "ClassMethodProtocol",
) -> None:
    """Check what a dry run of `_decompose` returned against the inners.

    Args:
        calculate_default: The result of the dry run.
        owner_class: The composite class.
        bound_method: The `_decompose` method bound to its class (part of the contract of an outcome verifier; not used here).
    """

    # 1. The inners of the class
    inners = owner_class._inners

    # 2. The number of items
    if len(calculate_default) != len(inners):
        raise_decompose_invalid_outcome_length(
            calculate_default,
            inners,
            owner_class,
        )

    # 3. Each item has the type of its inner
    for index, inner in enumerate(inners):
        value = calculate_default[index]
        expected_type = inner.meta.value_type
        if not isinstance(value, expected_type):
            raise_decompose_invalid_item_type(
                value,
                inner,
                inners,
                owner_class,
            )


_DESIGN_NOTES = """
# verify_decompose_outcome — The Dry Run of `_decompose`

## Purpose
The outcome verifier that `process_classmethod` calls after it has run `_decompose` with the default
of the composite: one item per inner, each of the inner's type.

## What Is Not Required
An item does not have to equal the default of its inner. `_decompose` may split a value in any way that the
inners accept (a total can be returned whole in one inner and zero in the other), so only the type is checked.

## No Exception for Equal Values
A value of another type is refused even when it equals the default (`0` for a float inner): the setter
of the inner checks the type first, so such a value would fail only later, when a value is assigned.
"""
