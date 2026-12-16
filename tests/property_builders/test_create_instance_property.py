from typing import Any

import pytest

from simplibs.object.property_builders import create_instance_property

TEXT = (
    "Instance of the inner element `{name}`.\n\n"
    "The getter returns the instance of the atom or composition stored in the "
    "private slot `{private}`.\n"
    "This property is read-only – assigning a new instance is not allowed."
)


def test_it_is_a_read_only_property(width_class) -> None:
    result = create_instance_property(width_class.meta, ("_width",))

    assert isinstance(result, property)
    assert result.fget is not None
    assert result.fset is None


def test_the_getter_gives_the_instance_on_the_path(width_class, area) -> None:
    assert create_instance_property(width_class.meta, ("_width",)).fget(area) is area._width


def test_the_getter_follows_a_longer_path(width_class, volume) -> None:
    assert create_instance_property(width_class.meta, ("_area", "_width")).fget(volume) is volume._area._width


def test_the_getter_of_a_composite_gives_the_inner_composite_instance(area_class, volume) -> None:
    assert create_instance_property(area_class.meta, ("_area",)).fget(volume) is volume._area


def test_the_getter_fails_on_a_path_that_leads_nowhere(width_class, area) -> None:
    with pytest.raises(AttributeError):
        create_instance_property(width_class.meta, ("_nowhere",)).fget(area)


def test_the_getter_is_annotated_to_return_anything(width_class) -> None:
    assert create_instance_property(width_class.meta, ("_width",)).fget.__annotations__ == {"return": Any}


@pytest.mark.parametrize(
    ("meta_fixture", "name", "private"),
    [("width_class", "width", "_width"), ("area_class", "area", "_area")],
    ids=["atom", "composite"],
)
def test_the_property_describes_itself(request, meta_fixture, name, private) -> None:
    inner = request.getfixturevalue(meta_fixture)

    assert create_instance_property(inner.meta, (private,)).__doc__ == TEXT.format(name=name, private=private)
