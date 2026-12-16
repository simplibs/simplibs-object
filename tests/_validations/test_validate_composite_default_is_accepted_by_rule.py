from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.exception.testing.tools import Kwargs
from simplibs.object._validations import validate_composite_default_is_accepted_by_rule
from simplibs.sentinels import UNSET

DEFAULTS = [
    pytest.param(6, id="int"),
    pytest.param(0, id="zero"),
    pytest.param("text", id="text"),
    pytest.param(None, id="none"),
]


@pytest.mark.parametrize("default_value", DEFAULTS)
def test_validate_composite_default_is_accepted_by_rule_contract(subtests: Any, area_class, default_value) -> None:
    exc = assert_exception_function(
        subtests,
        validate_composite_default_is_accepted_by_rule,
        invalid_params=(False, area_class, area_class.validate, Kwargs(default_value=default_value)),
        valid_params=(True, area_class, area_class.validate, Kwargs(default_value=default_value)),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_DEFAULT_REJECTED_BY_VALIDATE_ERROR",
        label="calculated default",
        value=default_value,
        expected="A calculated default that the rule '_validate' accepts.",
        problem=(
            "The rule '_validate' of 'Area' returned False for the default that '_logic' "
            f"calculates from the defaults of the inners, {default_value!r}."
        ),
        context="Metadata validation for: Area._validate",
        how_to_fix=(
            "Change '_validate' so that it accepts the default of the composite.",
            "Or change '_logic' or the defaults of the inners, so that the calculated default is valid.",
            "A composite starts with its calculated default, so that default has to be a valid value.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)


@pytest.mark.parametrize("calculated_value", [True, None, 0, "", [], UNSET], ids=["True", "None", "0", "empty-text", "empty-list", "UNSET"])
def test_only_the_value_false_counts_as_a_rejection(area_class, calculated_value) -> None:
    validate_composite_default_is_accepted_by_rule(calculated_value, area_class, area_class.validate, default_value=6)
