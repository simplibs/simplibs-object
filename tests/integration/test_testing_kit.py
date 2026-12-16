import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object import create_simple_object
from simplibs.object.testing import InnerValue, ObjectCase, assert_simple_object, random_data_filler
from simplibs.randomize import LocalRegistry


def counting_registry(start: int = 10) -> LocalRegistry:
    numbers = iter(range(start, start + 10_000))
    registry = LocalRegistry()
    registry.add(int, lambda **kwargs: next(numbers))
    return registry


def test_a_case_runs_the_whole_kit_on_a_composite(subtests, area_class) -> None:
    case = ObjectCase(
        test_class=area_class,
        test_value_change=12,
        test_reactivity_up=InnerValue("height", 7),
        test_reactivity_down=24,
        test_mutability=18,
        test_immutability=9,
    )

    instance = case.run_test(subtests)

    assert instance is not None
    assert instance.meta.class_name == "Area"


def test_a_case_runs_the_whole_kit_on_a_two_level_composite(subtests, volume_class) -> None:
    case = ObjectCase(
        test_class=volume_class,
        test_value_change=24,
        test_reactivity_up=InnerValue("area.width", 10),
        test_reactivity_down=48,
        test_mutability=36,
        test_immutability=18,
    )

    case.run_test(subtests, intro="two levels: ")


def test_a_case_runs_the_kit_on_a_constant(subtests, width_class) -> None:
    ObjectCase(test_class=width_class, test_value_change=5, test_mutability=6, test_immutability=7).run_test(subtests)


def test_a_case_that_asks_for_less_runs_less(subtests, area_class) -> None:
    ObjectCase(test_class=area_class).run_test(subtests, deep_check=False)


def test_a_class_with_a_rule_passes_the_kit(subtests) -> None:
    counted = create_simple_object("Counted", default=2, value_type=int, validate=lambda value: value >= 0)

    assert_simple_object(subtests, counted, test_value_change=9)


def test_a_composite_whose_reactivity_is_broken_is_reported(recorder, area_class, monkeypatch) -> None:
    monkeypatch.setattr(type(area_class()), "_recalculate_self", lambda self: None)

    assert_simple_object(recorder, area_class, test_reactivity_up=InnerValue("width", 10))

    assert any("composite_changed" in name for name in recorder.failed)


def test_the_filler_fills_a_tree_and_the_tree_stays_consistent(volume) -> None:
    random_data_filler(volume, registry=counting_registry(10))

    area = volume.area_instance
    assert area.value == area.width * area.height
    assert volume.value == volume.area * volume.depth


def test_the_filler_gives_the_same_tree_when_it_gets_the_same_numbers(volume_class) -> None:
    first, second = volume_class(), volume_class()

    random_data_filler(first, registry=counting_registry(10))
    random_data_filler(second, registry=counting_registry(10))

    assert first.value == second.value


def test_the_filler_leaves_an_immutable_tree_alone(volume_class) -> None:
    volume = volume_class(mutable=False)

    random_data_filler(volume, registry=counting_registry(10))

    assert volume.value == 12


def test_the_filler_refuses_what_is_not_an_instance(volume_class) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        random_data_filler(volume_class)

    assert caught.value.error_name == "OBJECT_RANDOMIZE_INSTANCE_IS_SIMPLE_CONSTANT_BASE_ERROR"
