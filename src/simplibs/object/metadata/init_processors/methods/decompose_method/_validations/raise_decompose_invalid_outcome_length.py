from typing import TYPE_CHECKING, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.shared_api import exception_info_for_classmethod
# Annotations
if TYPE_CHECKING:
    from ......protocols import SimpleClassLike


def raise_decompose_invalid_outcome_length(
    calculate_default: tuple,
    inners: tuple,
    owner_class: "SimpleClassLike",
) -> NoReturn:
    """Raise the error for a `_decompose` that returns a different number of items than there are inners.

    Args:
        calculate_default: What the dry run returned.
        inners: The `_inners` of the class.
        owner_class: The composite class.
    """

    # 1. The facts for the message
    _, method_name, context = exception_info_for_classmethod(owner_class, "_decompose")
    expected_count = len(inners)
    got_count = len(calculate_default)
    inner_names = tuple(inner.meta.name_snake for inner in inners)
    inner_defaults = tuple(repr(inner.meta.default) for inner in inners)

    # 2. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_DECOMPOSE_LENGTH_MISMATCH_ERROR",
        label="_decompose result",
        value=calculate_default,
        expected=repr(inner_names),
        problem=f"Expected {expected_count} items, received {got_count}.",
        context=context,
        how_to_fix=(
            "The '_decompose' method must return values matching the defined inner elements.",
            f"Ensure the return tuple contains exactly {expected_count} items.",
            f"Expected order: {', '.join(inner_names)}.",
            "Example based on default values:",
            f"    return ({', '.join(inner_defaults)})",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_decompose_invalid_outcome_length — `_decompose` Returned the Wrong Number of Items

## Purpose
`verify_decompose_outcome` compares the result of the dry run with the inners.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `OBJECT_DECOMPOSE_LENGTH_MISMATCH_ERROR`. The fix shows a return
statement built from the defaults of the inners.
"""
