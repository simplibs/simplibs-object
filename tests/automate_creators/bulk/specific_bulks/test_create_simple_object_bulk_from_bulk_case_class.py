import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.object import SimpleObject
from simplibs.object.automate_creators.bulk import BulkCase
from simplibs.object.automate_creators.bulk.specific_bulks import create_simple_object_bulk_from_bulk_case_class


def test_every_case_gives_its_class_in_order() -> None:
    result = create_simple_object_bulk_from_bulk_case_class([BulkCase("Width", default=2), BulkCase("Name", default="x")])

    assert [item.__name__ for item in result] == ["Width", "Name"]
    assert all(issubclass(item, SimpleConstant) for item in result)
    assert [item().value for item in result] == [2, "x"]


def test_a_case_with_inners_gives_a_composite_class(width_class, height_class) -> None:
    case = BulkCase("Area", inners=(width_class, height_class), logic=lambda width, height: width * height)

    (result,) = create_simple_object_bulk_from_bulk_case_class([case])

    assert issubclass(result, SimpleObject)
    assert result().value == 6


def test_a_case_can_ask_for_an_instance() -> None:
    (result,) = create_simple_object_bulk_from_bulk_case_class([BulkCase("Width", default=2, return_instance=True)])

    assert not isinstance(result, type)
    assert result.value == 2


def test_classes_and_instances_may_be_mixed() -> None:
    first, second = create_simple_object_bulk_from_bulk_case_class(
        [BulkCase("Width", default=2), BulkCase("Height", default=3, return_instance=True)]
    )

    assert isinstance(first, type)
    assert second.value == 3


@pytest.mark.parametrize("cases", [(), []], ids=["tuple", "list"])
def test_no_case_gives_nothing(cases) -> None:
    assert create_simple_object_bulk_from_bulk_case_class(cases) == []


def test_any_iterable_of_cases_will_do() -> None:
    result = create_simple_object_bulk_from_bulk_case_class(BulkCase("A" + str(i), default=i) for i in range(3))

    assert [item.__name__ for item in result] == ["A0", "A1", "A2"]


@pytest.mark.parametrize(("bad", "index"), [({"class_name": "A"}, 0), ("text", 1), (None, 2)])
def test_an_item_that_is_not_a_case_is_refused_with_its_place(bad, index) -> None:
    items = [BulkCase("A", default=1), BulkCase("B", default=2), BulkCase("C", default=3)]
    items[index] = bad

    with pytest.raises(SimpleRuntimeError) as caught:
        create_simple_object_bulk_from_bulk_case_class(items)

    assert caught.value.error_name == "OBJECT_BULK_ITEM_IS_NOT_BULK_DICT_ERROR"
    assert f"index {index}" in caught.value.problem
