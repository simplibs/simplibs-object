from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object import create_simple_object
from simplibs.object._validations import raise_class_not_decomposeable

WIDTH = create_simple_object("Width", default=2, value_type=int)
HEIGHT = create_simple_object("Height", default=3, value_type=int)

# A composite without `_decompose`, and one that has it but holds an inner composite that has not.
PLAIN = create_simple_object("Plain", inners=(WIDTH, HEIGHT), value_type=int, logic=lambda width, height: width * height)
OUTER = create_simple_object(
    "Outer",
    inners=(PLAIN, WIDTH),
    value_type=int,
    logic=lambda plain, width: plain * width,
    decompose=lambda value: (value // 2, 2),
)
PLAIN_OF_PLAIN = create_simple_object("Stack", inners=(PLAIN, WIDTH), value_type=int, logic=lambda plain, width: plain + width)

NO_METHOD = "Composite '{name}' does not define a method for decomposing values."
INNER_CANNOT = "Composite '{name}' defines a decomposition method, but some of its inner composite elements cannot be decomposed."

CASES = [
    # (the class, its name, the reason, the names of the inner composites that cannot decompose)
    pytest.param(PLAIN, "Plain", NO_METHOD, "None", id="no-method-and-only-constants"),
    pytest.param(OUTER, "Outer", INNER_CANNOT, "Plain", id="method-but-an-inner-cannot"),
    pytest.param(PLAIN_OF_PLAIN, "Stack", NO_METHOD, "Plain", id="no-method-and-an-inner-cannot"),
]


@pytest.mark.parametrize(("composite", "name", "reason", "offenders"), CASES)
def test_raise_class_not_decomposeable_contract(subtests: Any, composite, name, reason, offenders) -> None:
    exc = assert_exception_function(
        subtests,
        raise_class_not_decomposeable,
        invalid_params=(composite.meta,),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_COMPOSITE_NOT_DECOMPOSEABLE_ERROR",
        label="_decompose",
        value=name,
        expected="A composite that supports direct value assignment",
        problem=f"Direct assignment of a value to composite '{name}' is not possible. ",
        context=f"{reason.format(name=name)} Inner non-decomposable elements: {offenders}.",
        how_to_fix=(
            "This composite cannot accept a value directly because it cannot decompose "
            "the provided value into its inner elements.",
            "You can still modify the composite by changing its constant inner values, "
            "which will update the composite from the bottom up.",
            "If the composite is intentionally non-decomposable, this behavior is expected.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
