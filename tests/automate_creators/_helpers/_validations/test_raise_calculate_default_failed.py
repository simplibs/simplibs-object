import functools
from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._helpers._validations import raise_calculate_default_failed


def compute(cls, width, height):
    return width / height


ROWS = [
    # (the logic, the name the card gives it, the arguments, the error it raised)
    pytest.param(compute, "compute", (2, 0), ZeroDivisionError("division by zero"), id="named-function"),
    pytest.param(lambda cls, a: a, "<lambda>", (1,), KeyError("missing"), id="lambda"),
    pytest.param(compute, "compute", (), TypeError("wrong arguments"), id="no-arguments"),
]


@pytest.mark.parametrize(("logic", "name", "params", "error"), ROWS)
def test_raise_calculate_default_failed_contract(subtests: Any, logic, name, params, error) -> None:
    exc = assert_exception_function(
        subtests,
        raise_calculate_default_failed,
        invalid_params=(logic, params, error),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_CALCULATE_DEFAULT_FAILED_ERROR",
        label="logic",
        expected="A valid logic callable that executes successfully with default inner values",
        value={"logic": name, "params": params},
        problem=(
            f"Failed to infer default value using logic function '{name}'. "
            f"Execution raised {type(error).__name__}: {error}"
        ),
        context=(
            f"Attempted to execute logic '{name}' with inferred inner default arguments, "
            "to automatically determine the value type of a dynamic composite object."
        ),
        how_to_fix=(
            "Ensure the provided 'logic' callable handles initial default child values without raising exceptions.",
            "Verify that default values of all 'inners' are compatible with the operations inside 'logic'.",
            "Alternatively, explicitly specify the 'value_type' parameter in create_object_class / create_simple_object.",
        ),
        exception=error,
        verbose=False,
    )

    # Catchable as the type of the error that it wraps
    assert isinstance(exc, type(error))


def test_a_logic_without_a_name_is_shown_by_its_text() -> None:
    logic = functools.partial(len)

    with pytest.raises(SimpleDefinitionError) as caught:
        raise_calculate_default_failed(logic, (), ValueError("x"))

    assert caught.value.value == {"logic": str(logic), "params": ()}
