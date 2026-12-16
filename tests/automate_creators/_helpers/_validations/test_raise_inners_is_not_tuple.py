from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._helpers._validations import raise_inners_is_not_tuple

ROWS = [
    pytest.param([1], "list", id="list"),
    pytest.param(None, "NoneType", id="none"),
    pytest.param("ab", "str", id="text"),
    pytest.param({1}, "set", id="set"),
    pytest.param(5, "int", id="number"),
]


@pytest.mark.parametrize(("inners", "type_name"), ROWS)
def test_raise_inners_is_not_tuple_contract(subtests: Any, inners, type_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_inners_is_not_tuple,
        invalid_params=("Area", inners),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_INNERS_IS_NOT_TUPLE_ERROR",
        label="inners",
        expected="A tuple containing SimpleConstant subclasses",
        value=type_name,
        problem=(
            "Provided 'inners' argument for composite class 'Area' is not a tuple instance. "
            f"Received type '{type_name}' instead."
        ),
        context=(
            "Attempted to inspect child component blueprints for class 'Area', "
            "but container validation failed."
        ),
        how_to_fix=(
            "Wrap inner component classes inside a tuple container, e.g. inners=(FirstInner, SecondInner).",
            "Do not pass lists, sets, or single untupled class references directly.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
