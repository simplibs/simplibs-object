from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators._helpers._validations import raise_inner_is_not_simple_constant_subclass

ROWS = [
    # (the item, what the card calls it)
    pytest.param(5, "5", id="number"),
    pytest.param("Width", "'Width'", id="text"),
    pytest.param(None, "None", id="none"),
    pytest.param(int, "int", id="class-without-the-base"),
    pytest.param(len, "len", id="function"),
    pytest.param((1, 2), "(1, 2)", id="tuple"),
]


@pytest.mark.parametrize(("inner", "shown"), ROWS)
def test_raise_inner_is_not_simple_constant_subclass_contract(subtests: Any, inner, shown) -> None:
    exc = assert_exception_function(
        subtests,
        raise_inner_is_not_simple_constant_subclass,
        invalid_params=("Area", inner),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_CREATOR_INNER_IS_NOT_SIMPLE_CONSTANT_SUBCLASS_ERROR",
        label="inners",
        expected="A class deriving from SimpleConstant / SimpleObject base",
        value=shown,
        problem=(
            f"Item '{shown}' inside 'inners' tuple for class 'Area' "
            "is not a valid Simple framework class subclass."
        ),
        context=(
            "Inspecting child element blueprints to construct parameter dictionary "
            "for composite class 'Area'."
        ),
        how_to_fix=(
            "Ensure every item inside the 'inners' tuple inherits from SimpleConstant or SimpleObject.",
            "Do not pass primitive types (like int, str) or instantiated objects in the 'inners' tuple.",
            "Pass blueprint classes, e.g. inners=(MyConstantClass, MySubObjectClass).",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
