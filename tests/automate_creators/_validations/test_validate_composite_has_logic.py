from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._validations import validate_composite_has_logic
from simplibs.sentinels import UNSET

MISSING = [pytest.param(UNSET, id="UNSET"), pytest.param(None, id="None")]


@pytest.mark.parametrize("logic", MISSING)
def test_validate_composite_has_logic_contract(subtests: Any, logic) -> None:
    exc = assert_exception_function(
        subtests,
        validate_composite_has_logic,
        invalid_params=("Area", logic),
        valid_params=("Area", lambda width: width),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_COMPOSITE_HAS_LOGIC_ERROR",
        label="logic",
        expected="A valid non-None and non-UNSET callable logic function (logic not in (UNSET, None))",
        value=logic,
        problem=(
            "Composite class 'Area' specifies 'inners' but is missing the required 'logic' "
            f"calculation rule (received: {logic!r})."
        ),
        context=(
            "Dynamic creator inferred composite mode for class 'Area' because 'inners' was provided, "
            "but a valid logic pipeline was not supplied."
        ),
        how_to_fix=(
            "SimpleObject composites must derive their value from inner child components via a 'logic' function.",
            "Provide a callable 'logic' function (or lambda) accepting parameters corresponding to inner snake_case names.",
            "Do not pass None or UNSET for 'logic' when defining composite objects.",
            "Required for composites: 'inners', 'logic'. Optional: 'decompose', 'validate', 'value_type'.",
            "If this is a leaf constant: remove 'inners' and provide a static 'default' value instead.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
