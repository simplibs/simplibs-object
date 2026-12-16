import pytest
from typing import Any, TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.exception.testing import maybe_subtest
# Outers
from ...containers.InnerValue import InnerValue
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleInstanceLike


def resolve_inner_target(
    subtests: Any,
    instance: "SimpleInstanceLike",
    payload: InnerValue,
    *,
    name: str,
    verbose: bool = True,
) -> tuple["SimpleInstanceLike", Any] | None:
    """Find the inner instance that an `InnerValue` points at, and fail when the path leads nowhere.

    Args:
        subtests: The native pytest subtests fixture manager instance.
        instance: The root composite instance, where the path starts.
        payload: The `InnerValue` with the path and the new value.
        name: The name of the subtest that records the check.
        verbose: Enables an isolated subtest for the check.

    Returns:
        `(inner instance, value)`, or `None` when the path leads to no inner instance.
    """

    # 1. Walk the path
    target = payload.as_instance_tuple(instance)

    # 2. A path that leads nowhere is a failed check
    with maybe_subtest(subtests, name=name, verbose=verbose):
        if target is UNSET:
            pytest.fail(
                f"Path {'.'.join(payload.path)!r} does not lead to an inner instance of "
                f"'{instance.meta.class_name}'."
            )

    # 3. Nothing to give when the check failed (verbose mode records the failure and goes on)
    return None if target is UNSET else target


_DESIGN_NOTES = """
# resolve_inner_target — From an `InnerValue` to the Instance It Points At

## Purpose
The assertion of the constant layer, `assert_value_change`, acts on the instance it is given and knows nothing of
paths. A test that names an inner by a path (`InnerValue("area.width", 10)`) has to find that inner first. This
function does it for every place that accepts an `InnerValue`: `assert_reactivity_upward` and the
`test_value_change` of `assert_simple_object`.

## A Path That Leads Nowhere
It is a failed check with its own subtest, and the caller stops, because no inner exists to change.
"""
