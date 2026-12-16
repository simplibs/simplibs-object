import dataclasses

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.testing.containers import InnerValue
from simplibs.sentinels import UNSET


# The path.
@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("width", ("width",)),
        ("address.city", ("address", "city")),
        ("a.b.c.d", ("a", "b", "c", "d")),
        (("address", "city"), ("address", "city")),
        (["address", "city"], ("address", "city")),
        (("width",), ("width",)),
        ((part for part in ["a", "b"]), ("a", "b")),
    ],
    ids=["one-name", "dotted", "long-dotted", "tuple", "list", "tuple-of-one", "generator"],
)
def test_the_path_becomes_a_tuple_of_names(path, expected) -> None:
    assert InnerValue(path, 1).path == expected


def test_the_value_is_kept_as_it_is() -> None:
    value = [1, 2]

    assert InnerValue("a", value).value is value


@pytest.mark.parametrize("path", ["", (), []], ids=["empty-text", "empty-tuple", "empty-list"])
def test_an_empty_path_is_refused(path) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        InnerValue(path, 1)

    assert caught.value.error_name == "OBJECT_TESTING_INNER_VALUE_EMPTY_PATH_ERROR"


@pytest.mark.parametrize("path", [("a", 5), ["a", None], (1,), ("a", ("b",))], ids=["number", "none", "number-alone", "nested-tuple"])
def test_a_segment_that_is_not_a_text_is_refused(path) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        InnerValue(path, 1)

    assert caught.value.error_name == "OBJECT_TESTING_INNER_VALUE_INVALID_PATH_TYPE_ERROR"


# The container.
def test_it_cannot_be_changed() -> None:
    inner_value = InnerValue("a", 1)

    with pytest.raises(dataclasses.FrozenInstanceError):
        inner_value.value = 2
    with pytest.raises(dataclasses.FrozenInstanceError):
        inner_value.path = ("b",)


def test_two_with_the_same_path_and_value_are_equal() -> None:
    assert InnerValue("a.b", 1) == InnerValue(("a", "b"), 1)
    assert InnerValue("a.b", 1) != InnerValue("a.b", 2)
    assert InnerValue("a.b", 1) != InnerValue("a.c", 1)


def test_it_can_be_a_key_when_its_value_can() -> None:
    assert len({InnerValue("a", 1), InnerValue(("a",), 1)}) == 1


# Finding the inner instance.
def test_the_path_leads_to_the_instance_of_an_inner(area) -> None:
    result = InnerValue("width", 7).as_instance_tuple(area)

    assert result == (area.width_instance, 7)
    assert result[0] is area._width


def test_a_dotted_path_leads_through_the_instances_of_the_levels(volume) -> None:
    result = InnerValue("area.width", 7).as_instance_tuple(volume)

    assert result[0] is volume._area._width
    assert result[1] == 7


def test_a_tuple_path_leads_the_same_way(volume) -> None:
    assert InnerValue(("area", "height"), 5).as_instance_tuple(volume)[0] is volume._area._height


def test_the_root_value_is_the_second_item_whatever_it_is(area) -> None:
    assert InnerValue("width", None).as_instance_tuple(area) == (area.width_instance, None)


@pytest.mark.parametrize("path", ["nothing", "width.nothing", "nothing.width"], ids=["first", "second", "deeper"])
def test_a_path_that_leads_nowhere_gives_unset(area, path) -> None:
    assert InnerValue(path, 1).as_instance_tuple(area) is UNSET


def test_an_instance_that_is_none_on_the_way_gives_unset() -> None:
    class Holder:
        a_instance = None

    assert InnerValue("a.b", 1).as_instance_tuple(Holder()) is UNSET


def test_the_value_property_is_not_the_instance_property() -> None:
    class Plain:
        width = 5

    assert InnerValue("width", 1).as_instance_tuple(Plain()) is UNSET
