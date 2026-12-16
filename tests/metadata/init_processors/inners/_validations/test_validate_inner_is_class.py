from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.metadata.init_processors.inners._validations import validate_inner_is_class

ACCEPTABLE = (
    "Acceptable definition:",
    "class Area(SimpleObject):",
    "    _inners = (FirstElement, SecondElement)",
)

NOT_CLASSES = [
    pytest.param(5, id="number"),
    pytest.param("Width", id="text"),
    pytest.param(None, id="none"),
    pytest.param((1, 2), id="tuple"),
    pytest.param(len, id="function"),
]


@pytest.mark.parametrize("inner", NOT_CLASSES)
def test_validate_inner_is_class_contract(subtests: Any, width_class, area_class, inner) -> None:
    inners = (width_class, inner)

    exc = assert_exception_function(
        subtests,
        validate_inner_is_class,
        invalid_params=(inner, inners, area_class),
        valid_params=(width_class, (width_class,), area_class),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_INNERS_INNER_NOT_CLASS_ERROR",
        label="inner",
        value=inner,
        expected="Class inheriting from SimpleConstant or SimpleObject",
        problem=f"Inner element '{inner}' inside '{inners}' is not a class.",
        context="Area._inners validation",
        how_to_fix=(
            "Use class references, not instances.",
            "Example: MyElement, not MyElement().",
            "Ensure the item is not a string or primitive value.",
        ) + ACCEPTABLE,
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


def test_an_instance_of_an_inner_is_not_a_class(width_class, area_class) -> None:
    inner = width_class()

    with pytest.raises(SimpleDefinitionError) as caught:
        validate_inner_is_class(inner, (inner,), area_class)

    assert caught.value.error_name == "OBJECT_INNERS_INNER_NOT_CLASS_ERROR"
