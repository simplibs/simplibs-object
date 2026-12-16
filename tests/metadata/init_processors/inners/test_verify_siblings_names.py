import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.object import create_simple_object
from simplibs.object.metadata.init_processors.inners import verify_siblings_names


def make_atom(name: str):
    return create_simple_object(name, default=1, value_type=int)


def test_inners_with_different_names_are_fine(width_class, height_class, area_class) -> None:
    assert verify_siblings_names((width_class, height_class), area_class) is None


def test_a_composite_next_to_an_atom_is_fine(area_class, depth_class, volume_class) -> None:
    assert verify_siblings_names((area_class, depth_class), volume_class) is None


def test_the_same_inner_twice_collides(width_class, area_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify_siblings_names((width_class, width_class), area_class)

    assert caught.value.error_name == "OBJECT_INNERS_NAME_COLLISION_ERROR"


@pytest.mark.parametrize(
    ("first", "second"),
    [("Width", "WIDTH"), ("Width", "WidthInstance"), ("WidthInstance", "Width")],
    ids=["same-snake-name", "instance-name-of-another", "instance-name-of-another-reversed"],
)
def test_two_inners_that_make_the_same_attribute_collide(area_class, first, second) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify_siblings_names((make_atom(first), make_atom(second)), area_class)

    assert caught.value.error_name == "OBJECT_INNERS_NAME_COLLISION_ERROR"


@pytest.mark.parametrize("name", ["Value", "Meta", "Validate", "From", "InitMixins", "CalculateValue"])
def test_an_inner_with_a_reserved_name_is_refused(area_class, name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify_siblings_names((make_atom(name),), area_class)

    assert caught.value.error_name == "OBJECT_INNERS_NAME_RESERVED_ERROR"


def test_a_reserved_name_is_reported_before_a_collision(area_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify_siblings_names((make_atom("Value"), make_atom("Value")), area_class)

    assert caught.value.error_name == "OBJECT_INNERS_NAME_RESERVED_ERROR"
