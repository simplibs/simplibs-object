import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.metadata.composite_class._tools import create_plan_down


def test_the_function_is_named_after_the_class_it_is_made_for(area_class) -> None:
    assert create_plan_down(area_class.meta, "AreaBase").__qualname__ == "AreaBase._plan_down"


def test_it_plans_the_write_of_the_composite_and_of_its_inners_and_stores_nothing(area_class, area) -> None:
    pairs = []

    area._plan_down(12, pairs)

    assert [node for node, _ in pairs] == [area, area.width_instance, area.height_instance]
    assert [value for _, value in pairs] == [12, 4, 3]
    assert (area.value, area.width, area.height) == (6, 2, 3)


def test_none_is_planned_as_the_default(area) -> None:
    area.width_instance._value = 9
    pairs = []

    area._plan_down(None, pairs)

    assert pairs[0] == (area, 6)


def test_an_inner_composite_plans_its_own_inners(volume) -> None:
    pairs = []

    volume._plan_down(48, pairs)

    nodes = [node for node, _ in pairs]
    assert nodes == [volume, volume.area_instance, volume.area_instance.width_instance, volume.area_instance.height_instance, volume.depth_instance]
    assert [value for _, value in pairs] == [48, 24, 8, 3, 2]


def test_a_composite_that_cannot_decompose_refuses(plain_class) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        plain_class()._plan_down(12, [])

    assert caught.value.error_name == "OBJECT_COMPOSITE_NOT_DECOMPOSABLE_ERROR"


def test_an_immutable_instance_has_no_plan_down(area_class) -> None:
    assert not hasattr(area_class(mutable=False), "_plan_down")
