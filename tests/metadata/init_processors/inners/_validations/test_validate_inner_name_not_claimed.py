from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.metadata.init_processors.inners._validations import validate_inner_name_not_claimed

ACCEPTABLE = (
    "Acceptable definition:",
    "class Area(SimpleObject):",
    "    _inners = (FirstElement, SecondElement)",
)


@pytest.mark.parametrize("attr_name", ["width", "width_instance", "_width"])
def test_validate_inner_name_not_claimed_contract(subtests: Any, width_class, height_class, area_class, attr_name) -> None:
    exc = assert_exception_function(
        subtests,
        validate_inner_name_not_claimed,
        invalid_params=(attr_name, height_class, {attr_name: width_class}, area_class),
        valid_params=(attr_name, height_class, {"other": width_class}, area_class),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_INNERS_NAME_COLLISION_ERROR",
        label="inner attribute",
        value=attr_name,
        expected="Unique names of the direct inner components",
        problem=f"Inners 'Width' and 'Height' of 'Area' both produce the attribute '{attr_name}'.",
        context="Area._inners validation",
        how_to_fix=(
            "Rename one of 'Width' / 'Height'.",
            "Ensure you did not register the same class twice.",
            "Direct inners must differ in name_snake and in name_snake + '_instance'.",
        ) + ACCEPTABLE,
        exception=NameError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, NameError)


def test_an_empty_claim_collides_with_nothing(width_class, area_class) -> None:
    validate_inner_name_not_claimed("width", width_class, {}, area_class)
