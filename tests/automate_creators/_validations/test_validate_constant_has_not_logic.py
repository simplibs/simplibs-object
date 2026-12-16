from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._validations import validate_constant_has_not_logic
from simplibs.sentinels import UNSET

GIVEN = [
    pytest.param(len, id="function"),
    pytest.param(None, id="None-is-also-a-value"),
    pytest.param(5, id="number"),
]


@pytest.mark.parametrize("logic", GIVEN)
def test_validate_constant_has_not_logic_contract(subtests: Any, logic) -> None:
    exc = assert_exception_function(
        subtests,
        validate_constant_has_not_logic,
        invalid_params=("Width", logic),
        valid_params=("Width", UNSET),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_CONSTANT_HAS_NOT_LOGIC_ERROR",
        label="logic",
        expected="logic=UNSET when creating a SimpleConstant class",
        value=logic,
        problem="Constant class 'Width' received a 'logic' parameter, which is reserved for composite objects.",
        context="Dynamic creator detected 'inners' was UNSET but received 'logic' for class 'Width'.",
        how_to_fix=(
            "SimpleConstant leaf nodes store raw static values and do not support calculation rules ('logic').",
            "If this is a leaf node: remove the 'logic' argument. Allowed constant parameters: 'default', 'value_type', 'validate'.",
            "If this is a composite node: provide the 'inners' tuple specifying child component types alongside 'logic'.",
            "Required for composites: 'inners', 'logic'. Optional for composites: 'decompose', 'validate', 'value_type'.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
