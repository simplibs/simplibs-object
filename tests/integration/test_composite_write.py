"""The write of a composite as a whole: all of it happens, or nothing; and the copies of a tree."""

import copy
import pickle

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import settings as constant_settings
from simplibs.object import create_simple_object


@pytest.fixture
def limited_area_class(width_class, height_class):
    """`Area` with a rule: the area has to stay under 100."""
    return create_simple_object(
        "LimitedArea",
        inners=(width_class, height_class),
        value_type=int,
        logic=lambda width, height: width * height,
        decompose=lambda value: (value // 3, 3),
        validate=lambda value: value < 100,
    )


@pytest.fixture
def hook_calls(monkeypatch):
    calls: list[tuple] = []
    monkeypatch.setattr(constant_settings, "on_value_change", lambda cls, value, event: calls.append((cls.__name__, value, event)))
    return calls


def test_a_write_that_the_rule_of_the_composite_refuses_changes_nothing_and_reports_nothing(limited_area_class, hook_calls) -> None:
    area = limited_area_class()

    with pytest.raises(SimpleRuntimeError) as caught:
        area.width = 50

    assert caught.value.error_name == "CONSTANT_VALIDATE_REJECTED_VALUE_ERROR"
    assert (area.value, area.width, area.height) == (6, 2, 3)
    assert hook_calls == []


def test_a_write_that_a_locked_inner_refuses_changes_nothing(area, hook_calls) -> None:
    area.height_instance._locked = True

    with pytest.raises(SimpleRuntimeError) as caught:
        area.value = 30

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert (area.value, area.width, area.height) == (6, 2, 3)
    assert hook_calls == []


def test_a_successful_write_reports_every_changed_node_once(area, hook_calls) -> None:
    area.width = 5

    assert hook_calls == [("Width", 5, "set"), ("Area", 15, "set")]


def test_a_deep_copy_of_a_tree_keeps_the_values_and_the_locks(volume) -> None:
    volume.area_instance.height_instance._locked = True

    clone = copy.deepcopy(volume)

    assert (clone.value, clone.area, clone.depth) == (12, 6, 2)
    assert clone.area_instance.height_instance._locked is True
    assert clone.area_instance.width_instance._locked is False


def test_the_copy_of_a_tree_is_written_without_touching_the_original(volume) -> None:
    clone = copy.deepcopy(volume)

    clone.area_instance.width = 10

    assert (clone.value, volume.value) == (60, 12)


def test_a_composite_in_the_atom_mode_is_copied_as_well(area_class) -> None:
    atom = area_class(as_atom=True)

    assert copy.copy(atom).value == 6
    assert copy.deepcopy(atom).value == 6


@pytest.mark.parametrize("mutable", [True, False])
def test_an_immutable_composite_is_copied_as_well(area_class, mutable) -> None:
    instance = area_class(mutable=mutable)

    assert copy.deepcopy(instance).value == 6


def test_a_composite_cannot_be_pickled(area) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        pickle.dumps(area)

    assert caught.value.error_name == "BASE_INSTANCE_NOT_PICKLABLE_ERROR"


def test_inners_that_cannot_be_changed_one_by_one_are_changed_together(limited_area_class) -> None:
    area = limited_area_class()

    assert area.set_inners(width=20, height=4) is True
    assert (area.value, area.width, area.height) == (80, 20, 4)
