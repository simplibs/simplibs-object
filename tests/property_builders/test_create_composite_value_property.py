import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.property_builders import create_composite_value_property

GETTER_TEXT = "Value of type `int`.\n\nGetter returns the value of {whose}.\n"
SETTER_TEXT = "The setter decomposes the value into the inner elements, updates them and triggers an update cascade upwards."
IMMUTABLE_TEXT = "The instance is immutable: assigning raises CONSTANT_VALUE_LOCKED_ERROR."

DOCS = [
    # (mutable, path, the whole text of the property)
    pytest.param(True, None, GETTER_TEXT.format(whose="this composition") + SETTER_TEXT, id="mutable-itself"),
    pytest.param(False, None, GETTER_TEXT.format(whose="this composition") + IMMUTABLE_TEXT, id="immutable-itself"),
    pytest.param(True, ("_area",), GETTER_TEXT.format(whose="the inner composition") + SETTER_TEXT, id="mutable-inner"),
    pytest.param(False, ("_area",), GETTER_TEXT.format(whose="the inner composition") + IMMUTABLE_TEXT, id="immutable-inner"),
]


@pytest.mark.parametrize(("mutable", "path", "text"), DOCS)
def test_the_property_describes_itself(area_class, mutable, path, text) -> None:
    assert create_composite_value_property(area_class.meta, mutable=mutable, path=path).__doc__ == text


def test_it_is_a_property_with_a_getter_and_by_default_a_setter(area_class) -> None:
    result = create_composite_value_property(area_class.meta)

    assert isinstance(result, property)
    assert result.fget is not None
    assert result.fset is not None


def test_an_immutable_property_has_a_setter_that_only_refuses(area_class) -> None:
    immutable = area_class(mutable=False)
    result = create_composite_value_property(area_class.meta, mutable=False)

    with pytest.raises(SimpleRuntimeError) as caught:
        result.fset(immutable, 12)

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert caught.value.problem == "Instance 'AreaInstance' is immutable and its value cannot be modified."
    assert isinstance(caught.value, AttributeError)
    assert (immutable.value, immutable.width, immutable.height) == (6, 2, 3)


def test_the_getter_of_an_immutable_property_still_reads(area_class) -> None:
    assert create_composite_value_property(area_class.meta, mutable=False).fget(area_class(mutable=False)) == 6


def test_the_getter_gives_the_value_of_the_instance_itself(area_class, area) -> None:
    assert create_composite_value_property(area_class.meta).fget(area) == 6


def test_the_getter_with_a_path_gives_the_value_of_the_inner_composite(area_class, volume) -> None:
    assert create_composite_value_property(area_class.meta, path=("_area",)).fget(volume) == 6


def test_the_getter_knows_the_type_of_the_composite(area_class) -> None:
    assert create_composite_value_property(area_class.meta).fget.__annotations__ == {"return": int}


def test_the_setter_decomposes_the_value_into_the_inners(area_class, area) -> None:
    create_composite_value_property(area_class.meta).fset(area, 12)

    assert (area.value, area.width, area.height) == (12, 4, 3)


def test_the_setter_with_a_path_sets_the_inner_composite(area_class, volume) -> None:
    create_composite_value_property(area_class.meta, path=("_area",)).fset(volume, 12)

    assert (volume.area, volume.value) == (12, 24)
