import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.object import create_simple_object
from simplibs.object.metadata.init_processors.methods.decompose_method import verify_decompose_outcome


def verify(owner, outcome):
    return verify_decompose_outcome(outcome, owner, owner.meta.decompose)


def test_one_item_of_the_type_of_each_inner_is_valid(area_class) -> None:
    assert verify(area_class, (4, 3)) is None


def test_a_subclass_of_the_type_is_valid(area_class) -> None:
    class Count(int):
        pass

    assert verify(area_class, (Count(4), 3)) is None


def test_an_item_may_be_of_any_type_of_a_union(width_class) -> None:
    number = create_simple_object("Number", default=1, value_type=int | float)
    pair = create_simple_object("Pair", inners=(width_class, number), value_type=int, logic=lambda width, number: width)

    assert verify(pair, (4, 1.5)) is None
    assert verify(pair, (4, 2)) is None


@pytest.mark.parametrize("outcome", [(1,), (1, 2, 3), ()], ids=["too-short", "too-long", "empty"])
def test_a_wrong_number_of_items_is_refused(area_class, outcome) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify(area_class, outcome)

    assert caught.value.error_name == "OBJECT_DECOMPOSE_LENGTH_MISMATCH_ERROR"


@pytest.mark.parametrize(
    "outcome",
    [("x", 3), (4, "x"), (4.5, 3), (None, None)],
    ids=["first-is-text", "second-is-text", "first-is-float", "both-none"],
)
def test_an_item_of_another_type_is_refused(area_class, outcome) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify(area_class, outcome)

    assert caught.value.error_name == "OBJECT_DECOMPOSE_ITEM_TYPE_ERROR"


def test_the_number_of_items_is_checked_before_their_types(area_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify(area_class, ("x",))

    assert caught.value.error_name == "OBJECT_DECOMPOSE_LENGTH_MISMATCH_ERROR"


def test_the_card_names_the_first_item_that_does_not_fit(area_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify(area_class, (4, "x"))

    assert caught.value.problem == "Item 'height' does not match its expected type."
