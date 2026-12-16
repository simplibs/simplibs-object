from simplibs.object import create_simple_object
from simplibs.object.metadata.composite_class._tools import create_recalculate_self


class Odd:
    """A value that can be hashed but cannot be compared."""

    def __init__(self, number: int) -> None:
        self.number = number

    def __eq__(self, other):
        raise ValueError("cannot be compared")

    def __hash__(self) -> int:
        return 0


def make_counting_volume(area_class, depth_class, calls: list):
    def logic(cls, area, depth):
        calls.append((area, depth))
        return area * depth

    volume_class = create_simple_object("Counted", inners=(area_class, depth_class), value_type=int, logic=logic)
    calls.clear()
    return volume_class


def test_the_method_has_the_name_of_a_method_of_the_made_class(area_class) -> None:
    method = create_recalculate_self(area_class.meta, "Made")

    assert method.__name__ == "_recalculate_self"
    assert method.__qualname__ == "Made._recalculate_self"
    assert method.__annotations__ == {"return": None}


def test_it_calculates_the_value_from_the_current_values_of_the_inners(area_class, area) -> None:
    area._width._value = 10

    create_recalculate_self(area_class.meta, "Made")(area)

    assert area._value == 30


def test_it_passes_a_change_up_to_the_owner(area_class, volume_class, volume) -> None:
    area = volume._area
    area._width._value = 10

    create_recalculate_self(area_class.meta, "Made")(area)

    assert (volume.area, volume.value) == (30, 60)


def test_a_value_that_did_not_change_is_not_passed_up(area_class, depth_class) -> None:
    calls: list = []
    counted = make_counting_volume(area_class, depth_class, calls)()
    counted._area._width._value = 6
    counted._area._height._value = 1
    counted._area._value = 6

    create_recalculate_self(area_class.meta, "Made")(counted._area)

    assert calls == []


def test_a_value_that_cannot_be_compared_is_taken_as_changed(width_class, height_class) -> None:
    odd_class = create_simple_object(
        "Odd",
        inners=(width_class, height_class),
        value_type=Odd,
        logic=lambda width, height: Odd(width * height),
    )
    odd = odd_class()

    odd.width = 5

    assert odd.value.number == 15
