from typing import Any, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleObjectProtocol


def validate_decompose_result(
    cls: "SimpleObjectProtocol",
    value: Any,
    outcome: Any,
) -> None:
    """Check that `_decompose` returned a tuple with one item per inner.

    Args:
        cls: The composite class.
        value: The value that was decomposed.
        outcome: What `_decompose` returned.
    """

    # 1. Quiet exit: a tuple with one item per inner
    inners = cls.meta.inners
    if isinstance(outcome, tuple) and len(outcome) == len(inners):
        return

    # 2. The facts for the message
    class_name = cls.__name__
    inner_names = ", ".join(inner.__name__ for inner in inners)

    # 3. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_DECOMPOSE_RESULT_ERROR",
        label="_decompose result",
        value=outcome,
        expected=f"A tuple with {len(inners)} items, one per inner: ({inner_names})",
        problem=(
            f"The method '_decompose' of '{class_name}' returned {outcome!r}, "
            f"which is not a tuple with one item per inner."
        ),
        context=f"{class_name}.decompose_value({value!r})",
        how_to_fix=(
            f"Return a tuple with {len(inners)} items, in the order of '_inners': ({inner_names}).",
            "Return an item for every inner, also for the value that caused this error.",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# validate_decompose_result — One Item per Inner, at Run Time

## Purpose
The dry run of `_decompose` checks its outcome for the default only (`verify_decompose_outcome`). A rule
that splits another value into too few or too many items would be cut silently by `zip` when the items
are pushed into the inners. This check ends the call instead.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it as
well. `error_name` is `OBJECT_DECOMPOSE_RESULT_ERROR`.
"""
