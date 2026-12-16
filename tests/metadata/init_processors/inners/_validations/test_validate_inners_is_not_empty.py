from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.metadata.init_processors.inners._validations import validate_inners_is_not_empty

ACCEPTABLE = (
    "Acceptable definition:",
    "class Area(SimpleObject):",
    "    _inners = (FirstElement, SecondElement)",
)


def test_validate_inners_is_not_empty_contract(subtests: Any, width_class, area_class) -> None:
    exc = assert_exception_function(
        subtests,
        validate_inners_is_not_empty,
        invalid_params=((), area_class),
        valid_params=((width_class,), area_class),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_INNERS_EMPTY_ERROR",
        label="_inners",
        value=(),
        expected="Non-empty tuple of SimpleConstant / SimpleObject subclasses",
        problem="Class 'Area' defines '_inners' as an empty tuple.",
        context="Area._inners validation",
        how_to_fix=(
            "Remove '_inners' entirely if the class has no inner components.",
            "If this is a composition, define at least one inner element.",
        ) + ACCEPTABLE,
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)


@pytest.mark.parametrize("inners", [[], None, "", {}, 0], ids=["list", "none", "text", "dict", "zero"])
def test_only_an_empty_tuple_counts_as_empty(area_class, inners) -> None:
    validate_inners_is_not_empty(inners, area_class)
