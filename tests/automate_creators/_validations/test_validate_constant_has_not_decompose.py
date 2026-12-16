from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._validations import validate_constant_has_not_decompose
from simplibs.sentinels import UNSET

GIVEN = [
    pytest.param(len, id="function"),
    pytest.param(None, id="None-is-also-a-value"),
    pytest.param(5, id="number"),
]


@pytest.mark.parametrize("decompose", GIVEN)
def test_validate_constant_has_not_decompose_contract(subtests: Any, decompose) -> None:
    exc = assert_exception_function(
        subtests,
        validate_constant_has_not_decompose,
        invalid_params=("Width", decompose),
        valid_params=("Width", UNSET),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_CONSTANT_HAS_NOT_DECOMPOSE_ERROR",
        label="decompose",
        expected="decompose=UNSET when creating a SimpleConstant class",
        value=decompose,
        problem="Constant class 'Width' received a 'decompose' parameter, which is reserved for composite objects.",
        context="Dynamic creator detected 'inners' was UNSET but received 'decompose' for class 'Width'.",
        how_to_fix=(
            "SimpleConstant leaf nodes cannot be decomposed into inner children.",
            "If this is a leaf node: remove the 'decompose' argument. Allowed constant parameters: 'default', 'value_type', 'validate'.",
            "If this is a composite node: provide the 'inners' tuple specifying child component types.",
            "Required for composites: 'inners', 'logic'. Optional for composites: 'decompose', 'validate', 'value_type'.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
