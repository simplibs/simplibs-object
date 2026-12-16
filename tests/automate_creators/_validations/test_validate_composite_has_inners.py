from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._validations import validate_composite_has_inners
from simplibs.sentinels import UNSET

MISSING = [pytest.param(UNSET, id="UNSET"), pytest.param(None, id="None")]


@pytest.mark.parametrize("inners", MISSING)
def test_validate_composite_has_inners_contract(subtests: Any, width_class, inners) -> None:
    exc = assert_exception_function(
        subtests,
        validate_composite_has_inners,
        invalid_params=("Area", inners),
        valid_params=("Area", (width_class,)),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_COMPOSITE_HAS_INNERS_ERROR",
        label="inners",
        expected="A valid non-empty tuple of inner component classes (inners not in (UNSET, None))",
        value=inners,
        problem=(
            "Attempted to create composite class 'Area' without specifying required 'inners' "
            f"child components (received: {inners!r})."
        ),
        context=(
            "Dynamic creator requires child component blueprints ('inners') to build "
            "a composite SimpleObject node tree."
        ),
        how_to_fix=(
            "Provide a tuple of child component blueprint classes for 'inners', e.g. inners=(ChildClassA, ChildClassB).",
            "Do not pass None or UNSET for 'inners' when defining composite objects.",
            "Required for composites: 'inners', 'logic'. Optional: 'decompose', 'validate', 'value_type'.",
            "If this is a leaf constant: remove 'logic' and provide a static 'default' value instead.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)


@pytest.mark.parametrize("inners", [(), [], "", 0], ids=["empty-tuple", "empty-list", "empty-text", "zero"])
def test_only_unset_and_none_count_as_missing(inners) -> None:
    validate_composite_has_inners("Area", inners)
