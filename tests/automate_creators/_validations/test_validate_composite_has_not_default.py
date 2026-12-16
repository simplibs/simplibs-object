from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._validations import validate_composite_has_not_default
from simplibs.sentinels import UNSET

GIVEN = [
    pytest.param(5, id="number"),
    pytest.param(0, id="zero"),
    pytest.param(None, id="None-is-also-a-value"),
    pytest.param("text", id="text"),
]


@pytest.mark.parametrize("default", GIVEN)
def test_validate_composite_has_not_default_contract(subtests: Any, default) -> None:
    exc = assert_exception_function(
        subtests,
        validate_composite_has_not_default,
        invalid_params=("Area", default),
        valid_params=("Area", UNSET),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_COMPOSITE_HAS_NOT_DEFAULT_ERROR",
        label="default",
        expected="default=UNSET when creating a SimpleObject composite class",
        value=default,
        problem="Composite class 'Area' received a 'default' parameter, which is reserved for leaf constants.",
        context="Dynamic creator detected 'inners' tuple was provided for composite class 'Area'.",
        how_to_fix=(
            "SimpleObject composite values are dynamically derived from child 'inners' via 'logic' calculation.",
            "If this is a composite node: remove the 'default' argument.",
            "Required for composites: 'inners', 'logic'. Optional for composites: 'decompose', 'validate', 'value_type'.",
            "If this is a leaf constant: remove 'inners' and 'logic'. Constants require: 'default' (optional: 'validate', 'value_type').",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
