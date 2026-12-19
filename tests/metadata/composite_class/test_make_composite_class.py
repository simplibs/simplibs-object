import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object._constants import COMPOSITE_RESERVED_NAMES
from simplibs.object.metadata.composite_class import make_composite_class


def test_a_mutable_class_is_named_after_the_composite_and_the_atom_class_is_its_parent(area_class) -> None:
    result = make_composite_class(area_class.meta)

    assert result.__name__ == "AreaCompositeMutableBase"
    assert result.__bases__ == (area_class.meta.atom_class_mutable,)


def test_an_immutable_class_is_named_after_the_composite_and_the_atom_class_is_its_parent(area_class) -> None:
    result = make_composite_class(area_class.meta, mutable=False)

    assert result.__name__ == "AreaCompositeImmutableBase"
    assert result.__bases__ == (area_class.meta.atom_class_immutable,)


@pytest.mark.parametrize("mutable", [True, False])
def test_the_class_knows_its_metadata_and_can_be_instantiated(area_class, mutable) -> None:
    result = make_composite_class(area_class.meta, mutable=mutable)

    assert result.__metadata__ is area_class.meta
    assert result.__instantiable__ is True
    assert result.__doc__ == "Composite structural instance object tracking Area"


@pytest.mark.parametrize("mutable", [True, False])
def test_there_is_a_slot_for_every_inner(volume_class, mutable) -> None:
    assert make_composite_class(volume_class.meta, mutable=mutable).__slots__ == ("_area", "_depth")


@pytest.mark.parametrize("mutable", [True, False])
def test_the_names_of_the_inners_are_reserved_next_to_the_names_of_a_composite(area_class, mutable) -> None:
    result = make_composite_class(area_class.meta, mutable=mutable)

    expected = COMPOSITE_RESERVED_NAMES | {"width", "width_instance", "_width", "height", "height_instance", "_height"}
    assert result.__reserved_names__ == expected


@pytest.mark.parametrize("mutable", [True, False])
def test_there_are_the_properties_of_every_inner_and_the_value(area_class, mutable) -> None:
    result = make_composite_class(area_class.meta, mutable=mutable)

    for name in ("value", "width", "width_instance", "height", "height_instance"):
        assert isinstance(vars(result)[name], property)


def test_a_mutable_class_can_be_written_by_the_planned_writes(area_class) -> None:
    result = make_composite_class(area_class.meta)

    for name in ("_compose", "_copy_values", "_plan_down", "set_inners"):
        assert callable(vars(result)[name])
    assert vars(result)["value"].fset is not None


def test_an_immutable_class_can_calculate_and_copy_but_cannot_be_written(area_class) -> None:
    result = make_composite_class(area_class.meta, mutable=False)

    assert callable(vars(result)["_compose"])
    assert callable(vars(result)["_copy_values"])
    assert "_plan_down" not in vars(result)
    assert "set_inners" not in vars(result)
    assert vars(result)["value"].fset is not None
    assert vars(result)["width"].fset is not None
    assert vars(result)["width_instance"].fset is None


@pytest.mark.parametrize("attribute", ["value", "width", "height"])
def test_an_immutable_instance_refuses_every_value_with_the_card_of_the_library(area_class, attribute) -> None:
    immutable = area_class(mutable=False)

    with pytest.raises(SimpleRuntimeError) as caught:
        setattr(immutable, attribute, 5)

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert (immutable.value, immutable.width, immutable.height) == (6, 2, 3)


def test_the_class_of_the_metadata_is_made_in_the_same_way(area_class) -> None:
    made = make_composite_class(area_class.meta)
    kept = area_class.meta.composite_class_mutable

    assert (made.__name__, made.__slots__, sorted(vars(made))) == (kept.__name__, kept.__slots__, sorted(vars(kept)))
