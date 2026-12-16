import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.property_builders import create_properties_for_inner


def test_an_atom_inner_gives_its_value_and_its_instance(width_class) -> None:
    assert list(create_properties_for_inner(width_class.meta)) == ["width", "width_instance"]


def test_a_composite_inner_gives_its_value_and_its_instance(area_class) -> None:
    assert list(create_properties_for_inner(area_class.meta)) == ["area", "area_instance"]


def test_both_are_properties(width_class) -> None:
    properties = create_properties_for_inner(width_class.meta)

    assert all(isinstance(item, property) for item in properties.values())


@pytest.mark.parametrize("inner", ["width_class", "area_class"], ids=["atom", "composite"])
def test_the_instance_property_is_read_only_and_the_value_property_is_writable(request, inner) -> None:
    meta = request.getfixturevalue(inner).meta
    name = meta.name_snake

    properties = create_properties_for_inner(meta)

    assert properties[f"{name}_instance"].fset is None
    assert properties[name].fset is not None


@pytest.mark.parametrize("inner", ["width_class", "area_class"], ids=["atom", "composite"])
def test_an_immutable_inner_refuses_the_value_and_has_no_setter_for_the_instance(request, inner) -> None:
    meta = request.getfixturevalue(inner).meta
    name = meta.name_snake

    properties = create_properties_for_inner(meta, mutable=False)

    assert properties[name].fset is not None
    assert properties[f"{name}_instance"].fset is None


@pytest.mark.parametrize(
    ("inner", "holder"),
    [("width_class", "area_class"), ("area_class", "volume_class")],
    ids=["atom", "composite"],
)
def test_the_value_of_an_immutable_inner_refuses_with_the_locked_card(request, inner, holder) -> None:
    meta = request.getfixturevalue(inner).meta
    instance = request.getfixturevalue(holder)(mutable=False)
    properties = create_properties_for_inner(meta, mutable=False)

    with pytest.raises(SimpleRuntimeError) as caught:
        properties[meta.name_snake].fset(instance, 1)

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert getattr(instance, meta.name_snake) == (2 if meta.name_snake == "width" else 6)


def test_the_properties_read_the_inner_of_the_composite(width_class, area) -> None:
    properties = create_properties_for_inner(width_class.meta)

    assert properties["width"].fget(area) == 2
    assert properties["width_instance"].fget(area) is area._width


def test_the_path_leads_to_the_parent_of_the_inner(width_class, volume) -> None:
    properties = create_properties_for_inner(width_class.meta, ("_area",))

    assert properties["width"].fget(volume) == 2
    assert properties["width_instance"].fget(volume) is volume._area._width


def test_the_value_property_of_an_atom_stores_the_value_and_the_change_goes_up(width_class, area) -> None:
    create_properties_for_inner(width_class.meta)["width"].fset(area, 10)

    assert (area.width, area.value) == (10, 30)


def test_the_value_property_of_a_composite_decomposes_the_value(area_class, volume) -> None:
    create_properties_for_inner(area_class.meta)["area"].fset(volume, 12)

    assert (volume.area, volume.area_instance.width, volume.value) == (12, 4, 24)
