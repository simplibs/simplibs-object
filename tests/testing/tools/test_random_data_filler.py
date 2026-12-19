import sys

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object import create_simple_object
from simplibs.randomize import LocalRegistry, RandomizeError
from simplibs.object.testing.tools import random_data_filler

randomize_value_module = sys.modules["simplibs.object.testing.tools.randomize_value"]


def counting_registry(start: int = 10) -> LocalRegistry:
    """A registry whose randomizer of `int` counts up from `start`, so every value is new."""
    numbers = iter(range(start, start + 1000))
    registry = LocalRegistry()
    registry.add(int, lambda **kwargs: next(numbers))
    return registry


def refused(call) -> str:
    with pytest.raises(SimpleRuntimeError) as caught:
        call()
    return caught.value.error_name


# What it does.
def test_it_fills_a_constant_with_a_random_value(width_class) -> None:
    instance = width_class()

    random_data_filler(instance, registry=counting_registry(10))

    assert instance.value == 10


def test_it_returns_the_same_instance(width_class) -> None:
    instance = width_class()

    assert random_data_filler(instance, registry=counting_registry()) is instance


def test_it_fills_a_composite_from_the_top_and_then_every_inner(area) -> None:
    random_data_filler(area, registry=counting_registry(10))

    # The value of the composite is a best effort (10 cannot be split into 2 and 3 without a rest), the inners
    # are always filled; whatever the order of the numbers, the tree ends consistent and changed.
    assert (area.width, area.height) != (2, 3)
    assert area.value == area.width * area.height


def test_it_fills_a_tree_of_two_levels(volume) -> None:
    random_data_filler(volume, registry=counting_registry(10))

    area = volume.area_instance
    assert volume.value == volume.area * volume.depth
    assert area.value == area.width * area.height
    assert (area.width, area.height, volume.depth) != (2, 3, 2)


def test_a_composite_that_cannot_decompose_is_filled_only_through_its_inners(plain_class) -> None:
    instance = plain_class()

    random_data_filler(instance, registry=counting_registry(10))

    assert (instance.width, instance.height) == (10, 11)
    assert instance.value == 110


def test_an_instance_in_the_atom_mode_has_no_inners_to_fill(area_class) -> None:
    instance = area_class(as_atom=True)

    random_data_filler(instance, registry=counting_registry(10))

    assert instance.value == 10


# The lookup of the randomizer and the retries.
def test_without_a_registry_the_global_randomizer_is_used(monkeypatch, width_class) -> None:
    asked: list = []
    monkeypatch.setattr(randomize_value_module, "randomize", lambda value_type: asked.append(value_type) or 99)
    instance = width_class()

    random_data_filler(instance, retries=3)

    assert asked == [int]
    assert instance.value == 99


def test_the_retries_are_handed_to_every_leaf(width_class) -> None:
    registry = LocalRegistry()
    registry.add(int, lambda **kwargs: 2)

    assert refused(lambda: random_data_filler(width_class(), retries=4, registry=registry)) == (
        "OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR"
    )


# Immutable and locked instances.
def test_an_immutable_instance_is_left_alone_by_default(area_class) -> None:
    instance = area_class(mutable=False)

    random_data_filler(instance, registry=counting_registry())

    assert instance.value == 6


def test_a_locked_instance_is_left_alone_by_default(width_class) -> None:
    instance = width_class()
    instance._locked = True

    random_data_filler(instance, registry=counting_registry())

    assert instance.value == 2


def test_an_immutable_instance_is_attempted_when_it_is_not_skipped(width_class) -> None:
    error = refused(lambda: random_data_filler(width_class(mutable=False), registry=counting_registry(), skip_immutable=False))

    assert error == "OBJECT_RANDOMIZE_INSTANCE_NOT_WRITABLE_ERROR"


def test_a_locked_inner_is_skipped_while_the_rest_is_filled(area) -> None:
    area._height._locked = True

    random_data_filler(area, registry=counting_registry(10))

    assert area.height == 3
    assert area.width != 2
    assert area.value == area.width * 3


# A type that has no randomizer.
@pytest.fixture
def odd_instance():
    class Odd:
        pass

    return create_simple_object("OddValue", default=Odd(), value_type=Odd)()


def test_a_type_without_a_randomizer_raises_the_error_of_the_randomizer(odd_instance) -> None:
    with pytest.raises(RandomizeError):
        random_data_filler(odd_instance, registry=LocalRegistry())


def test_a_type_without_a_randomizer_is_passed_by_when_it_is_allowed(odd_instance) -> None:
    value = odd_instance.value

    random_data_filler(odd_instance, registry=LocalRegistry(), skip_unregistered=True)

    assert odd_instance.value is value


def test_the_allowance_of_unregistered_types_reaches_the_inners() -> None:
    class Odd:
        pass

    odd = create_simple_object("OddValue", default=Odd(), value_type=Odd)
    width = create_simple_object("Width", default=2, value_type=int)
    holder = create_simple_object("Holder", inners=(odd, width), value_type=int, logic=lambda odd_value, width: width)()

    random_data_filler(holder, registry=counting_registry(10), skip_unregistered=True)

    assert holder.width == 10


# The arguments.
@pytest.mark.parametrize(
    ("kwargs", "error_name"),
    [
        ({"instance": 5}, "OBJECT_RANDOMIZE_INSTANCE_IS_SIMPLE_CONSTANT_BASE_ERROR"),
        ({"retries": 0}, "OBJECT_RANDOMIZE_RETRIES_IS_GREATER_THAN_ZERO_ERROR"),
        ({"retries": 2.5}, "OBJECT_RANDOMIZE_RETRIES_IS_INT_ERROR"),
        ({"registry": 5}, "OBJECT_RANDOMIZE_REGISTRY_IS_RANDOMIZE_REGISTRY_BASE_ERROR"),
        ({"skip_unregistered": "yes"}, "OBJECT_RANDOMIZE_SKIP_UNREGISTERED_IS_BOOL_ERROR"),
        ({"skip_immutable": None}, "OBJECT_RANDOMIZE_SKIP_IMMUTABLE_IS_BOOL_ERROR"),
    ],
    ids=["instance", "retries-zero", "retries-float", "registry", "skip-unregistered", "skip-immutable"],
)
def test_a_wrong_argument_is_refused_with_its_card(width_class, kwargs, error_name) -> None:
    arguments = {"instance": width_class()} | kwargs

    assert refused(lambda: random_data_filler(**arguments)) == error_name


def test_without_the_check_the_arguments_are_not_looked_at(area) -> None:
    random_data_filler(area, registry=counting_registry(10), retries=5, validate=False)

    assert area.value == area.width * area.height


def test_a_composite_whose_top_down_fill_fails_for_another_reason_than_exhaustion_is_not_hidden(area, monkeypatch) -> None:
    filler_module = sys.modules["simplibs.object.testing.tools.random_data_filler"]

    def failing(*args, **kwargs):
        raise SimpleRuntimeError(error_name="SOMETHING_ELSE_ERROR", label="x", value=1, problem="Another failure.")

    monkeypatch.setattr(filler_module, "randomize_value", failing)

    assert refused(lambda: random_data_filler(area, registry=counting_registry())) == "SOMETHING_ELSE_ERROR"
