from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.metadata.init_processors.inners._validations import validate_inner_is_simple_subclass

ACCEPTABLE = (
    "Acceptable definition:",
    "class Area(SimpleObject):",
    "    _inners = (FirstElement, SecondElement)",
)

NOT_CONSTANTS = [
    pytest.param(int, id="int"),
    pytest.param(str, id="str"),
    pytest.param(object, id="object"),
    pytest.param(Exception, id="exception"),
]


@pytest.mark.parametrize("inner", NOT_CONSTANTS)
def test_validate_inner_is_simple_subclass_contract(subtests: Any, width_class, area_class, inner) -> None:
    exc = assert_exception_function(
        subtests,
        validate_inner_is_simple_subclass,
        invalid_params=(inner, area_class),
        valid_params=(width_class, area_class),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_INNERS_INNER_NOT_CONSTANT_SUBCLASS_ERROR",
        label="inner",
        value=inner,
        expected="Subclass of SimpleConstant or SimpleObject",
        problem=f"Inner element '{inner}' does not inherit from SimpleConstant.",
        context="Area._inners validation",
        how_to_fix=(
            "Ensure the class inherits from SimpleConstant or SimpleObject.",
            "Verify the inheritance tree of the failing class.",
            "Check that you imported the correct class definition.",
        ) + ACCEPTABLE,
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


def test_a_composite_class_is_a_subclass_of_a_constant(area_class, volume_class) -> None:
    validate_inner_is_simple_subclass(area_class, volume_class)
