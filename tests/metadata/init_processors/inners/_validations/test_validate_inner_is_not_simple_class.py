from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.constant import SimpleConstant
from simplibs.object import SimpleObject
from simplibs.object.metadata.init_processors.inners._validations import validate_inner_is_not_simple_class

ACCEPTABLE = (
    "Acceptable definition:",
    "class Area(SimpleObject):",
    "    _inners = (FirstElement, SecondElement)",
)


@pytest.mark.parametrize("inner", [SimpleConstant, SimpleObject], ids=["SimpleConstant", "SimpleObject"])
def test_validate_inner_is_not_simple_class_contract(subtests: Any, width_class, area_class, inner) -> None:
    exc = assert_exception_function(
        subtests,
        validate_inner_is_not_simple_class,
        invalid_params=(inner, area_class),
        valid_params=(width_class, area_class),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_INNERS_INNER_IS_BASE_CLASS_ERROR",
        label="inner",
        value=inner,
        expected="Concrete subclass of SimpleConstant or SimpleObject",
        problem=f"Class 'Area' declares base class '{inner.__name__}' inside _inners.",
        context="Area._inners validation",
        how_to_fix=(
            "Use concrete subclasses, not the base framework classes.",
            "SimpleObject and SimpleConstant serve only as inheritance roots.",
            "Replace this reference with a specific subclass representing actual data.",
        ) + ACCEPTABLE,
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


def test_a_composite_class_is_a_concrete_inner(area_class, volume_class) -> None:
    validate_inner_is_not_simple_class(area_class, volume_class)
