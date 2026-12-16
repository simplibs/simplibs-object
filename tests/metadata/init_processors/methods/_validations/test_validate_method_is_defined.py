from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.metadata.init_processors.methods._validations import validate_method_is_defined

STRUCTURE = ("Expected structure:", "class Area(SimpleObject):", "    ...")


def defined(method_name: str) -> type:
    return type("Area", (), {method_name: classmethod(lambda cls: None)})


@pytest.mark.parametrize("method_name", ["_logic", "_decompose", "_validate"])
def test_validate_method_is_defined_contract(subtests: Any, method_name) -> None:
    info = ("Area", method_name, f"Metadata validation for: Area.{method_name}")

    exc = assert_exception_function(
        subtests,
        validate_method_is_defined,
        invalid_params=(method_name, type("Area", (), {}), info, STRUCTURE),
        valid_params=(method_name, defined(method_name), info, STRUCTURE),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_METHOD_NOT_DEFINED_ERROR",
        label="_method",
        value=method_name,
        expected=f"Method '{method_name}' must be declared in class 'Area'.",
        problem="Class 'Area' does not define this method.",
        context=f"Metadata validation for: Area.{method_name}",
        how_to_fix=(
            f"Add '{method_name}' directly to the class definition.",
            "Decorate it with '@classmethod'.",
            "Ensure its parameters match the expected signature.",
        ) + STRUCTURE,
        exception=AttributeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, AttributeError)


def test_a_method_that_only_the_parent_defines_is_not_defined() -> None:
    parent = defined("_logic")
    child = type("Area", (parent,), {})
    info = ("Area", "_logic", "Metadata validation for: Area._logic")

    with pytest.raises(SimpleDefinitionError) as caught:
        validate_method_is_defined("_logic", child, info, STRUCTURE)

    assert caught.value.error_name == "OBJECT_METHOD_NOT_DEFINED_ERROR"
