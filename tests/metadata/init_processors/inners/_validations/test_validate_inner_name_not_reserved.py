from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.metadata.init_processors.inners._validations import validate_inner_name_not_reserved

ACCEPTABLE = (
    "Acceptable definition:",
    "class Area(SimpleObject):",
    "    _inners = (FirstElement, SecondElement)",
)

RESERVED = [
    pytest.param("value", id="value"),
    pytest.param("meta", id="meta"),
    pytest.param("calculate_value", id="method-of-a-composite"),
    pytest.param("_inners", id="declarative-attribute"),
    pytest.param("init_mixins", id="for-mixins"),
    pytest.param("from", id="keyword"),
    pytest.param("class", id="another-keyword"),
]


@pytest.mark.parametrize("attr_name", RESERVED)
def test_validate_inner_name_not_reserved_contract(subtests: Any, width_class, area_class, attr_name) -> None:
    exc = assert_exception_function(
        subtests,
        validate_inner_name_not_reserved,
        invalid_params=(attr_name, width_class, area_class),
        valid_params=("width", width_class, area_class),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_INNERS_NAME_RESERVED_ERROR",
        label="inner attribute",
        value=attr_name,
        expected="Inner names that do not clash with the API of the composite instance",
        problem=(
            "Inner 'Width' of 'Area' would create the attribute "
            f"'{attr_name}', which is reserved by the framework."
        ),
        context="Area._inners validation",
        how_to_fix=(
            "Rename the class 'Width'.",
            "Names such as Value, Owner, Meta, Validate or Normalize, and the keywords of Python (From, Class), are reserved.",
        ) + ACCEPTABLE,
        exception=NameError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, NameError)
