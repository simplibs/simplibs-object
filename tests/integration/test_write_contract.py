"""What a write promises, scenario by scenario: all of it happens, or nothing; and the composite holds what its inners say."""

import copy

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import settings as constant_settings
from simplibs.object import create_simple_object


@pytest.fixture
def positive_classes():
    width = create_simple_object("Width", default=2, value_type=int, validate=lambda value: value > 0)
    height = create_simple_object("Height", default=3, value_type=int, validate=lambda value: value > 0)
    return width, height


@pytest.fixture
def make_area(positive_classes):
    width, height = positive_classes

    def make(*, logic=lambda width, height: width * height, decompose=lambda value: (value // 3, 3), **kwargs):
        return create_simple_object("Area", inners=(width, height), value_type=int, logic=logic, decompose=decompose, **kwargs)

    return make


@pytest.fixture
def hook_calls(monkeypatch):
    calls: list[tuple] = []
    monkeypatch.setattr(constant_settings, "on_value_change", lambda cls, value, event: calls.append((cls.__name__, value, event)))
    return calls


def state(area) -> tuple:
    return area.value, area.width, area.height


def error_name(exc_info) -> str:
    return exc_info.value.error_name


def test_a_write_into_an_inner_changes_the_inner_and_the_composite(make_area) -> None:
    area = make_area()()

    area.width = 5

    assert state(area) == (15, 5, 3)


def test_a_decompose_that_gives_an_inner_a_forbidden_value_is_refused_and_nothing_changes(make_area) -> None:
    area = make_area(decompose=lambda value: (-1, 3))()

    with pytest.raises(SimpleRuntimeError) as caught:
        area.value = 12

    assert error_name(caught) == "CONSTANT_VALIDATE_REJECTED_VALUE_ERROR"
    assert state(area) == (6, 2, 3)


def test_a_logic_that_fails_for_a_valid_inner_lets_the_exception_through_and_nothing_changes(make_area) -> None:
    area = make_area(logic=lambda width, height: width // (height - 1))()

    with pytest.raises(ZeroDivisionError):
        area.height = 1

    assert state(area) == (1, 2, 3)


def test_the_second_inner_that_refuses_its_part_leaves_the_first_one_unchanged(make_area) -> None:
    area = make_area(decompose=lambda value: (value // 3, -5))()

    with pytest.raises(SimpleRuntimeError):
        area.value = 12

    assert state(area) == (6, 2, 3)


def test_a_logic_that_returns_the_wrong_type_is_refused_and_nothing_changes(make_area) -> None:
    area = make_area(logic=lambda width, height: width * height if width < 5 else "far")()

    with pytest.raises(SimpleRuntimeError) as caught:
        area.width = 9

    assert error_name(caught) == "CONSTANT_VALUE_NOT_OF_TYPE_ERROR"
    assert state(area) == (6, 2, 3)


def test_a_decompose_that_returns_too_few_items_is_refused_and_nothing_changes(make_area) -> None:
    area = make_area(decompose=lambda value: (value // 3, 3) if value != 99 else (1,))()

    with pytest.raises(SimpleRuntimeError) as caught:
        area.value = 99

    assert error_name(caught) == "OBJECT_DECOMPOSE_RESULT_ERROR"
    assert state(area) == (6, 2, 3)


def test_a_rule_of_the_composite_is_applied_to_the_value_that_a_write_of_an_inner_gives(make_area) -> None:
    area = make_area(validate=lambda value: value < 20)()

    with pytest.raises(SimpleRuntimeError) as caught:
        area.width = 9

    assert error_name(caught) == "CONSTANT_VALIDATE_REJECTED_VALUE_ERROR"
    assert state(area) == (6, 2, 3)


def test_a_composite_without_a_rule_of_its_own_is_checked_for_the_type_only(make_area) -> None:
    area = make_area()()

    area.width = 1000

    assert area.value == 3000


def test_a_value_that_cannot_be_split_exactly_reads_back_as_what_the_inners_give(make_area) -> None:
    area = make_area()()

    area.value = 31

    assert state(area) == (30, 10, 3)


def test_a_locked_composite_refuses_a_write_into_its_inner_and_nothing_changes(make_area) -> None:
    area = make_area()()
    area._locked = True

    with pytest.raises(SimpleRuntimeError) as caught:
        area.width = 9

    assert error_name(caught) == "CONSTANT_VALUE_LOCKED_ERROR"
    assert state(area) == (6, 2, 3)


def test_every_changed_node_is_reported_once_and_only_after_all_of_them_are_stored(make_area, hook_calls, monkeypatch) -> None:
    area = make_area()()
    seen_at_the_call: list[tuple] = []
    original = constant_settings.on_value_change

    def hook(cls, value, event):
        seen_at_the_call.append(state(area))
        original(cls, value, event)

    monkeypatch.setattr(constant_settings, "on_value_change", hook)

    area.value = 30

    assert hook_calls == [("Width", 10, "set"), ("Area", 30, "set")]
    assert seen_at_the_call == [(30, 10, 3), (30, 10, 3)]


def test_a_write_that_changes_nothing_reports_nothing(make_area, hook_calls) -> None:
    area = make_area()()

    area.value = 6
    area.width = 2

    assert hook_calls == []


# How many times a rule runs.
@pytest.fixture
def counted(positive_classes):
    counts = {"inner": 0, "composite": 0}
    height = positive_classes[1]

    def inner_rule(value) -> bool:
        counts["inner"] += 1
        return value > 0

    def composite_rule(value) -> bool:
        counts["composite"] += 1
        return True

    width = create_simple_object("Width", default=2, value_type=int, validate=inner_rule)
    area_class = create_simple_object(
        "Area", inners=(width, height), value_type=int, logic=lambda width, height: width * height,
        decompose=lambda value: (value // 3, 3), validate=composite_rule,
    )
    area = area_class()
    counts.update(inner=0, composite=0)   # what the definition and the creation ran does not count
    return area, counts


def test_the_rule_of_an_inner_runs_once_for_a_write_into_it(counted) -> None:
    area, counts = counted

    area.width = 5

    assert counts == {"inner": 1, "composite": 1}


def test_the_rule_of_an_inner_runs_once_for_a_write_into_the_composite(counted) -> None:
    area, counts = counted

    area.value = 30

    # The composite is checked before `_decompose` runs (so that it never gets a value that is refused) and
    # once more with the result; the inner is checked once.
    assert counts == {"inner": 1, "composite": 2}


def test_the_rule_of_an_inner_runs_once_for_set_inners(counted) -> None:
    area, counts = counted

    area.set_inners(width=7)

    assert counts == {"inner": 1, "composite": 1}


# The copy of a tree.
def test_a_deep_copy_keeps_one_object_that_two_inners_share() -> None:
    class Box:
        """Hashable by identity, changeable in place."""

    box = Box()
    left = create_simple_object("Left", default=box, value_type=Box)
    right = create_simple_object("Right", default=box, value_type=Box)
    pair = create_simple_object("Pair", inners=(left, right), value_type=tuple, logic=lambda left, right: (left, right))()

    clone = copy.deepcopy(pair)

    assert clone.left is clone.right
    assert clone.left is not box
    assert pair.left is box and pair.right is box
