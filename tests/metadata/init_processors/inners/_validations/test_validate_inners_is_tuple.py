from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.metadata.init_processors.inners._validations import validate_inners_is_tuple

ACCEPTABLE = (
    "Acceptable definition:",
    "class Area(SimpleObject):",
    "    _inners = (FirstElement, SecondElement)",
)

NOT_TUPLES = [
    pytest.param([1], id="list"),
    pytest.param(None, id="none"),
    pytest.param("ab", id="text"),
    pytest.param({1}, id="set"),
    pytest.param(5, id="number"),
]


@pytest.mark.parametrize("inners", NOT_TUPLES)
def test_validate_inners_is_tuple_contract(subtests: Any, width_class, area_class, inners) -> None:
    exc = assert_exception_function(
        subtests,
        validate_inners_is_tuple,
        invalid_params=(inners, area_class),
        valid_params=((width_class,), area_class),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_INNERS_NOT_TUPLE_ERROR",
        label="_inners",
        value=inners,
        expected="Tuple of SimpleConstant / SimpleObject subclasses",
        problem="Class 'Area' defines '_inners' using an invalid type.",
        context="Area._inners validation",
        how_to_fix=(
            "Define '_inners' as a tuple.",
            "Example: _inners = (ElementA, ElementB)",
            "Single element requires a trailing comma: (ElementA,)",
        ) + ACCEPTABLE,
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


def test_an_empty_tuple_is_still_a_tuple(area_class) -> None:
    validate_inners_is_tuple((), area_class)
