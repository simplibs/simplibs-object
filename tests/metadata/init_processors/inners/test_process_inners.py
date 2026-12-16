import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant import SimpleConstant
from simplibs.object import SimpleObject, create_simple_object
from simplibs.object.metadata.init_processors.inners import process_inners
from simplibs.sentinels import UNSET


def owner(**attributes):
    return type("Owner", (), attributes)


def test_a_valid_tuple_is_returned_as_it_is(width_class, height_class) -> None:
    inners = (width_class, height_class)

    assert process_inners(owner(_inners=inners)) is inners


def test_a_single_inner_is_valid(width_class) -> None:
    assert process_inners(owner(_inners=(width_class,))) == (width_class,)


def test_a_composite_inner_is_valid(area_class, depth_class) -> None:
    assert process_inners(owner(_inners=(area_class, depth_class))) == (area_class, depth_class)


def test_an_inherited_tuple_is_not_checked_again() -> None:
    parent = owner(_inners=5)
    child = type("Child", (parent,), {})

    assert process_inners(child) == 5


def test_an_inherited_tuple_is_returned_from_the_parent(width_class, height_class) -> None:
    parent = owner(_inners=(width_class, height_class))
    child = type("Child", (parent,), {})

    assert process_inners(child) == (width_class, height_class)


REFUSED = [
    # (what `_inners` holds, the card)
    pytest.param(UNSET, "OBJECT_INNERS_NOT_DEFINED_ERROR", id="not-defined"),
    pytest.param([1, 2], "OBJECT_INNERS_NOT_TUPLE_ERROR", id="list"),
    pytest.param("ab", "OBJECT_INNERS_NOT_TUPLE_ERROR", id="text"),
    pytest.param(None, "OBJECT_INNERS_NOT_TUPLE_ERROR", id="none"),
    pytest.param((), "OBJECT_INNERS_EMPTY_ERROR", id="empty-tuple"),
    pytest.param((5,), "OBJECT_INNERS_INNER_NOT_CLASS_ERROR", id="not-a-class"),
    pytest.param((int,), "OBJECT_INNERS_INNER_NOT_CONSTANT_SUBCLASS_ERROR", id="not-a-constant"),
    pytest.param((SimpleConstant,), "OBJECT_INNERS_INNER_IS_BASE_CLASS_ERROR", id="the-constant-base"),
    pytest.param((SimpleObject,), "OBJECT_INNERS_INNER_IS_BASE_CLASS_ERROR", id="the-object-base"),
]


@pytest.mark.parametrize(("inners", "error_name"), REFUSED)
def test_a_wrong_definition_is_refused_with_its_card(inners, error_name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process_inners(owner(_inners=inners))

    assert caught.value.error_name == error_name


def test_a_wrong_inner_next_to_a_right_one_is_refused(width_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process_inners(owner(_inners=(width_class, 5)))

    assert caught.value.error_name == "OBJECT_INNERS_INNER_NOT_CLASS_ERROR"


def test_a_name_collision_is_refused(width_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process_inners(owner(_inners=(width_class, width_class)))

    assert caught.value.error_name == "OBJECT_INNERS_NAME_COLLISION_ERROR"


def test_a_reserved_name_is_refused() -> None:
    value = create_simple_object("Value", default=1, value_type=int)

    with pytest.raises(SimpleDefinitionError) as caught:
        process_inners(owner(_inners=(value,)))

    assert caught.value.error_name == "OBJECT_INNERS_NAME_RESERVED_ERROR"
