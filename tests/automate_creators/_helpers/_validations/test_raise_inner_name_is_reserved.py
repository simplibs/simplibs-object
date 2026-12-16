from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._helpers._validations import raise_inner_name_is_reserved

NAMES = [pytest.param("value", id="value"), pytest.param("from", id="keyword"), pytest.param("meta", id="meta")]


@pytest.mark.parametrize("name", NAMES)
def test_raise_inner_name_is_reserved_contract(subtests: Any, width_class, name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_inner_name_is_reserved,
        invalid_params=("Area", width_class, name),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_INNER_NAME_RESERVED_ERROR",
        label="inners",
        expected="Inner classes whose names are free to be parameters of 'logic'",
        value=width_class,
        problem=(
            f"Inner 'Width' of 'Area' would be the parameter '{name}' of 'logic', "
            "which is reserved by the framework or is a keyword of Python."
        ),
        context=(
            "Dynamic creator for composite class 'Area' builds the signature of 'logic' "
            "from the names of its inners."
        ),
        how_to_fix=(
            "Rename the class 'Width'.",
            "Names such as Value, Owner, Meta or Validate, and the keywords of Python (From, Class), are reserved.",
        ),
        exception=NameError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, NameError)
