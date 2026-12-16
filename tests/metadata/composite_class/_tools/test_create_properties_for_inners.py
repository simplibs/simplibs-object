import pytest

from simplibs.object.metadata.composite_class._tools import create_properties_for_inners


def test_it_gives_the_value_and_the_instance_of_every_direct_inner(area_class) -> None:
    assert list(create_properties_for_inners(area_class.meta)) == ["width", "width_instance", "height", "height_instance"]


def test_only_the_direct_inners_are_listed(volume_class) -> None:
    assert list(create_properties_for_inners(volume_class.meta)) == ["area", "area_instance", "depth", "depth_instance"]


def test_all_are_properties(area_class) -> None:
    assert all(isinstance(item, property) for item in create_properties_for_inners(area_class.meta).values())


def test_the_value_properties_have_a_setter_by_default(area_class) -> None:
    properties = create_properties_for_inners(area_class.meta)

    assert properties["width"].fset is not None
    assert properties["height"].fset is not None
    assert properties["width_instance"].fset is None


def test_an_immutable_composite_refuses_every_value_and_has_no_setter_for_an_instance(volume_class) -> None:
    properties = create_properties_for_inners(volume_class.meta, mutable=False)

    assert all((item.fset is None) == name.endswith("_instance") for name, item in properties.items())


@pytest.mark.parametrize("name", ["width", "width_instance"])
def test_the_properties_read_the_inner_of_the_instance(area, area_class, name) -> None:
    value = create_properties_for_inners(area_class.meta)[name].fget(area)

    assert value == 2 if name == "width" else value is area._width
