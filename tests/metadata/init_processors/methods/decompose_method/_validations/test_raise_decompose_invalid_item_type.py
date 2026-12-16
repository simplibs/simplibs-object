from typing import Any

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object import create_simple_object
from simplibs.object.metadata.init_processors.methods.decompose_method._validations import raise_decompose_invalid_item_type

NUMBER = create_simple_object("Number", default=1, value_type=int | float)

ROWS = [
    # (the item, the inners that the class has, the position of the inner, the name of the inner, the text of its type, the defaults in the example)
    pytest.param("x", "width_class", "height_class", 0, "width", "int", "(2, 3)", id="text-for-int"),
    pytest.param(1.5, "width_class", "height_class", 1, "height", "int", "(2, 3)", id="float-for-int"),
    pytest.param(None, "width_class", "number", 1, "number", "int | float", "(2, 1)", id="none-for-union"),
    pytest.param("x", "number", "height_class", 0, "number", "int | float", "(1, 3)", id="union-is-written-as-a-union"),
]


@pytest.mark.parametrize(("item", "first", "second", "position", "inner_name", "type_text", "defaults"), ROWS)
def test_raise_decompose_invalid_item_type_contract(
    subtests: Any, request, area_class, item, first, second, position, inner_name, type_text, defaults,
) -> None:
    inners = tuple(NUMBER if name == "number" else request.getfixturevalue(name) for name in (first, second))
    order = ", ".join(inner.meta.name_snake for inner in inners)

    exc = assert_exception_function(
        subtests,
        raise_decompose_invalid_item_type,
        invalid_params=(item, inners[position], inners, area_class),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_DECOMPOSE_ITEM_TYPE_ERROR",
        label="_decompose item",
        value=item,
        expected=type_text,
        problem=f"Item '{inner_name}' does not match its expected type.",
        context="Metadata validation for: Area._decompose",
        how_to_fix=(
            f"Ensure that '{inner_name}' is computed as an instance of '{type_text}'.",
            f"Received type: '{type(item).__name__}'.",
            "Verify that the returned tuple preserves the exact order defined in '_inners'.",
            f"Expected order: {order}.",
            "Example based on default values:",
            f"    return {defaults}",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


def test_the_example_shows_the_defaults_of_every_inner_as_their_repr(width_class, area_class) -> None:
    text = create_simple_object("Label", default="a b", value_type=str)
    inners = (width_class, text)

    with pytest.raises(SimpleDefinitionError) as caught:
        raise_decompose_invalid_item_type(5, text, inners, area_class)

    assert "    return (2, 'a b')" in caught.value.how_to_fix
