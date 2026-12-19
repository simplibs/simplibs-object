from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.testing.tools._validations import validate_instance_is_simple_constant_base

NOT_INSTANCES = [
    pytest.param(5, id="number"),
    pytest.param("text", id="text"),
    pytest.param(None, id="none"),
    pytest.param(object(), id="object"),
]


@pytest.mark.parametrize("candidate", NOT_INSTANCES)
def test_validate_instance_is_simple_constant_base_contract(subtests: Any, width_class, candidate) -> None:
    exc = assert_exception_function(
        subtests,
        validate_instance_is_simple_constant_base,
        invalid_params=(candidate,),
        valid_params=(width_class(),),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_RANDOMIZE_INSTANCE_IS_SIMPLE_CONSTANT_BASE_ERROR",
        label="instance",
        expected="An instance inheriting from SimpleConstant or SimpleObject.",
        value=type(candidate).__name__,
        problem=(
            "Provided instance does not derive from SimpleConstant.",
            "Random data fill operations require a Simple framework instance.",
        ),
        context=(
            f"Received object: {candidate!r}.",
            f"Received type: '{type(candidate).__name__}'",
        ),
        how_to_fix=(
            "Pass a valid SimpleConstant or SimpleObject instance to random_data_filler / randomize_value.",
            "Ensure the object was initialized via the Simple ecosystem base classes.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


def test_an_instance_of_a_composite_is_valid(area) -> None:
    validate_instance_is_simple_constant_base(area)


def test_a_class_is_not_an_instance(width_class) -> None:
    with pytest.raises(SimpleRuntimeError):
        validate_instance_is_simple_constant_base(width_class)
