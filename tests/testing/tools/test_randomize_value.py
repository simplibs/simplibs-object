import sys

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object import create_simple_object
from simplibs.randomize import LocalRegistry, RandomizeError
from simplibs.object.testing.tools import randomize_value

randomize_value_module = sys.modules["simplibs.object.testing.tools.randomize_value"]


def registry_of(*values) -> LocalRegistry:
    """A registry whose randomizer of `int` hands out the given values one after another."""
    queue = iter(values)
    registry = LocalRegistry()
    registry.add(int, lambda **kwargs: next(queue))
    return registry


def refused(call) -> str:
    with pytest.raises(SimpleRuntimeError) as caught:
        call()
    return caught.value.error_name


# What it does.
def test_it_gives_the_instance_a_new_random_value(width_class) -> None:
    instance = width_class()

    randomize_value(instance, retries=3, registry=registry_of(42))

    assert instance.value == 42


def test_it_returns_the_same_instance(width_class) -> None:
    instance = width_class()

    assert randomize_value(instance, retries=3, registry=registry_of(42)) is instance


def test_a_value_equal_to_the_current_one_is_drawn_again(width_class) -> None:
    instance = width_class()

    randomize_value(instance, retries=3, registry=registry_of(2, 2, 7))

    assert instance.value == 7


def test_it_stops_after_the_first_value_that_is_accepted(width_class) -> None:
    drawn: list[int] = []
    registry = LocalRegistry()
    registry.add(int, lambda **kwargs: drawn.append(1) or 5)

    randomize_value(width_class(), retries=10, registry=registry)

    assert drawn == [1]


def test_a_value_that_the_instance_refuses_is_drawn_again() -> None:
    positive = create_simple_object("Positive", default=1, value_type=int, validate=lambda value: value > 0)
    instance = positive()

    randomize_value(instance, retries=3, registry=registry_of(-5, 0, 8))

    assert instance.value == 8


def test_a_composite_that_can_decompose_gets_a_new_value_and_its_inners_follow(area) -> None:
    randomize_value(area, retries=3, registry=registry_of(30))

    assert (area.value, area.width, area.height) == (30, 10, 3)


# The lookup of the randomizer.
def test_without_a_registry_the_global_randomizer_is_used(monkeypatch, width_class) -> None:
    asked: list = []
    monkeypatch.setattr(randomize_value_module, "randomize", lambda value_type: asked.append(value_type) or 99)
    instance = width_class()

    randomize_value(instance, retries=3, registry=None)

    assert asked == [int]
    assert instance.value == 99


def test_with_a_registry_the_global_randomizer_is_not_asked(monkeypatch, width_class) -> None:
    monkeypatch.setattr(randomize_value_module, "randomize", lambda value_type: pytest.fail("the global randomizer was asked"))

    randomize_value(width_class(), retries=3, registry=registry_of(5))


# What happens when it cannot succeed.
@pytest.mark.parametrize("retries", [1, 3])
def test_when_every_value_is_equal_or_refused_it_gives_up_with_its_card(width_class, retries) -> None:
    drawn: list[int] = []
    registry = LocalRegistry()
    registry.add(int, lambda **kwargs: drawn.append(1) or 2)

    assert refused(lambda: randomize_value(width_class(), retries=retries, registry=registry)) == (
        "OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR"
    )
    assert len(drawn) == retries


def test_a_composite_that_cannot_decompose_cannot_take_a_value(plain_class) -> None:
    error = refused(lambda: randomize_value(plain_class(), retries=2, registry=registry_of(1, 2, 3)))

    assert error == "OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR"


def test_an_immutable_instance_cannot_take_a_value(width_class) -> None:
    error = refused(lambda: randomize_value(width_class(mutable=False), retries=2, registry=registry_of(1, 2, 3)))

    assert error == "OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR"


# A type that has no randomizer.
@pytest.fixture
def odd_instance():
    class Odd:
        pass

    return create_simple_object("OddValue", default=Odd(), value_type=Odd)()


def test_a_type_without_a_randomizer_raises_the_error_of_the_randomizer(odd_instance) -> None:
    with pytest.raises(RandomizeError):
        randomize_value(odd_instance, retries=3, registry=LocalRegistry())


def test_a_type_without_a_randomizer_is_passed_by_when_it_is_allowed(odd_instance) -> None:
    value = odd_instance.value

    result = randomize_value(odd_instance, retries=3, registry=LocalRegistry(), skip_unregistered=True)

    assert result is odd_instance
    assert odd_instance.value is value


# The arguments.
@pytest.mark.parametrize(
    ("kwargs", "error_name"),
    [
        ({"instance": 5}, "OBJECT_RANDOMIZE_INSTANCE_IS_SIMPLE_CONSTANT_BASE_ERROR"),
        ({"retries": 0}, "OBJECT_RANDOMIZE_RETRIES_IS_GREATER_THAN_ZERO_ERROR"),
        ({"retries": -2}, "OBJECT_RANDOMIZE_RETRIES_IS_GREATER_THAN_ZERO_ERROR"),
        ({"retries": "3"}, "OBJECT_RANDOMIZE_RETRIES_IS_INT_ERROR"),
        ({"retries": True}, "OBJECT_RANDOMIZE_RETRIES_IS_INT_ERROR"),
        ({"registry": "registry"}, "OBJECT_RANDOMIZE_REGISTRY_IS_RANDOMIZE_REGISTRY_BASE_ERROR"),
        ({"skip_unregistered": 1}, "OBJECT_RANDOMIZE_SKIP_UNREGISTERED_IS_BOOL_ERROR"),
    ],
    ids=["instance", "retries-zero", "retries-negative", "retries-text", "retries-bool", "registry", "skip"],
)
def test_a_wrong_argument_is_refused_with_its_card(width_class, kwargs, error_name) -> None:
    arguments = {"instance": width_class(), "retries": 3, "registry": registry_of(5), "skip_unregistered": False} | kwargs

    assert refused(lambda: randomize_value(**arguments)) == error_name


def test_without_the_check_a_wrong_argument_is_not_looked_at(width_class) -> None:
    # No attempt is made at all, so the card that ends it is the one of the exhausted attempts.
    error = refused(lambda: randomize_value(width_class(), retries=0, registry=registry_of(5), validate=False))

    assert error == "OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR"


def test_a_registry_that_is_none_is_a_valid_argument(monkeypatch, width_class) -> None:
    monkeypatch.setattr(randomize_value_module, "randomize", lambda value_type: 77)
    instance = width_class()

    randomize_value(instance, retries=3, registry=None)

    assert instance.value == 77


def test_a_randomizer_that_fails_is_not_passed_by_even_when_unregistered_types_are_skipped(width_class) -> None:
    registry = LocalRegistry()

    def broken(**kwargs):
        raise RuntimeError("the randomizer is broken")

    registry.add(int, broken)

    with pytest.raises(RandomizeError) as caught:
        randomize_value(width_class(), retries=3, registry=registry, skip_unregistered=True)

    assert caught.value.error_name == "RANDOMIZE_RESOLVE_EXECUTION_FAILED_ERROR"


def test_a_registry_that_counts_as_empty_is_still_the_one_that_is_used(width_class) -> None:
    class EmptyLooking(LocalRegistry):
        used = False

        def __len__(self) -> int:
            return 0

        def randomize(self, *args, **kwargs):
            type(self).used = True
            return super().randomize(*args, **kwargs)

    randomize_value(width_class(), retries=3, registry=EmptyLooking())

    assert EmptyLooking.used is True
