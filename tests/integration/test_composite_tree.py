import pytest

from simplibs.base.exceptions import SimpleDefinitionError, SimpleRuntimeError
from simplibs.object import SimpleObject, create_object_class, create_simple_object


@pytest.fixture
def cuboid_class(volume_class, width_class):
    """A tree of three levels: `Cuboid` of `Volume` (of `Area` and `Depth`) and `Weight`."""
    weight = create_simple_object("Weight", default=3, value_type=int)
    return create_simple_object(
        "Cuboid",
        inners=(volume_class, weight),
        value_type=int,
        logic=lambda volume, weight: volume * weight,
        decompose=lambda value: (value // 3, 3),
    )


def test_a_change_at_the_bottom_goes_up_through_every_level(cuboid_class) -> None:
    cuboid = cuboid_class()

    cuboid.volume_instance.area_instance.width = 10

    assert cuboid.volume_instance.area == 30
    assert cuboid.volume == 60
    assert cuboid.value == 180


def test_a_change_at_the_top_goes_down_through_every_level(cuboid_class) -> None:
    cuboid = cuboid_class()

    cuboid.value = 72

    assert (cuboid.volume, cuboid.weight) == (24, 3)
    assert (cuboid.volume_instance.area, cuboid.volume_instance.depth) == (12, 2)
    assert (cuboid.volume_instance.area_instance.width, cuboid.volume_instance.area_instance.height) == (4, 3)


def test_the_value_is_the_same_after_going_down_and_coming_back_up(cuboid_class) -> None:
    cuboid = cuboid_class()

    cuboid.value = 72
    cuboid.volume_instance.area_instance.width = 4

    assert cuboid.value == 72


def test_a_change_in_one_branch_does_not_touch_the_other(cuboid_class) -> None:
    cuboid = cuboid_class()

    cuboid.weight = 5

    assert cuboid.volume == 12
    assert cuboid.value == 60


def test_two_instances_of_one_class_do_not_share_their_inners(cuboid_class) -> None:
    first, second = cuboid_class(), cuboid_class()

    first.volume_instance.area_instance.width = 10

    assert second.volume_instance.area_instance.width == 2
    assert second.value == 36


def test_the_same_inner_class_in_two_places_gives_two_instances(width_class, height_class) -> None:
    pair = create_simple_object("Pair", inners=(width_class, height_class), value_type=int, logic=lambda width, height: width + height)
    double = create_simple_object("Double", inners=(pair, create_simple_object("Offset", default=1, value_type=int)), value_type=int, logic=lambda pair, offset: pair + offset)

    first, second = double(), double()
    first.pair_instance.width = 10

    assert (first.value, second.value) == (14, 6)


def test_the_tree_knows_the_names_of_all_its_nodes(cuboid_class) -> None:
    assert cuboid_class.meta.node_names_set == {"cuboid", "volume", "area", "width", "height", "depth", "weight"}
    assert cuboid_class.meta.names_unique is True


def test_the_methods_of_the_class_work_through_the_levels(cuboid_class) -> None:
    assert cuboid_class.calculate_value(24, 3) == 72
    assert cuboid_class.decompose_value(72) == (24, 3)


def test_an_immutable_instance_holds_the_whole_tree_and_cannot_be_changed(cuboid_class) -> None:
    cuboid = cuboid_class(mutable=False)

    assert cuboid.value == 36
    with pytest.raises(AttributeError):
        cuboid.value = 72
    with pytest.raises(AttributeError):
        cuboid.weight = 5


def test_an_instance_in_the_atom_mode_is_one_value_without_inners(cuboid_class) -> None:
    cuboid = cuboid_class(as_atom=True)

    cuboid.value = 72

    assert cuboid.value == 72
    assert not hasattr(cuboid, "volume")


def test_a_class_written_by_hand_and_a_class_of_the_creator_behave_alike(width_class, height_class) -> None:
    class Made(SimpleObject):
        _inners = (width_class, height_class)
        _type = int

        @classmethod
        def _logic(cls, width, height):
            return width * height

        @classmethod
        def _decompose(cls, value):
            return value // 3, 3

    created = create_object_class("Created", (width_class, height_class), lambda width, height: width * height, decompose=lambda value: (value // 3, 3))
    made, other = Made(), created()

    for instance in (made, other):
        instance.value = 24
        instance.width = 5

    assert (made.value, made.height) == (other.value, other.height) == (15, 3)


def test_a_value_that_the_rule_refuses_changes_nothing_in_the_tree(width_class, height_class) -> None:
    positive = create_simple_object(
        "Positive",
        inners=(width_class, height_class),
        value_type=int,
        logic=lambda width, height: width * height,
        decompose=lambda value: (value // 3, 3),
        validate=lambda value: value > 0,
    )()

    with pytest.raises(SimpleRuntimeError):
        positive.value = -5

    assert (positive.value, positive.width, positive.height) == (6, 2, 3)


def test_a_wrong_value_for_an_inner_changes_nothing(cuboid_class) -> None:
    cuboid = cuboid_class()

    with pytest.raises(SimpleRuntimeError):
        cuboid.volume_instance.area_instance.width = "wide"

    assert cuboid.value == 36


def test_a_definition_that_repeats_an_inner_is_refused_when_the_class_is_written(width_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:

        class Twice(SimpleObject):
            _inners = (width_class, width_class)
            _type = int

            @classmethod
            def _logic(cls, width):
                return width

    assert caught.value.error_name == "OBJECT_INNERS_NAME_COLLISION_ERROR"


def test_a_tree_with_a_repeated_name_deep_down_is_allowed_but_not_unique(area_class, width_class, depth_class) -> None:
    wide = create_simple_object("Wide", inners=(width_class, depth_class), value_type=int, logic=lambda width, depth: width * depth)
    outer = create_simple_object("Outer", inners=(area_class, wide), value_type=int, logic=lambda area, wide: area * wide)

    instance = outer()
    instance.area_instance.width = 10

    assert outer.meta.names_unique is False
    assert instance.value == 30 * 4
