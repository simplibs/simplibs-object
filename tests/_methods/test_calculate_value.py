import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object import create_simple_object
from simplibs.object._methods import calculate_value

RESULTS = [
    # (positional, keywords, what `_logic` of Area returns)
    pytest.param((), {}, 6, id="the-defaults"),
    pytest.param((5, 5), {}, 25, id="both-positional"),
    pytest.param((None, 5), {}, 10, id="none-takes-the-default"),
    pytest.param((), {"height": 4}, 8, id="keyword"),
    pytest.param((5,), {"height": 4}, 20, id="positional-and-keyword"),
    pytest.param((0, 9), {}, 0, id="a-zero-result"),
]


@pytest.mark.parametrize(("args", "kwargs", "expected"), RESULTS)
def test_it_gives_what_the_logic_gives(area_class, args, kwargs, expected) -> None:
    assert calculate_value(area_class, *args, **kwargs) == expected


def test_the_method_of_the_class_is_this_function(area_class) -> None:
    assert area_class.calculate_value(5, 5) == calculate_value(area_class, 5, 5) == 25


def test_the_logic_is_called_once_with_every_value_by_name(width_class, height_class) -> None:
    calls: list[dict] = []

    def logic(cls, width, height):
        calls.append({"width": width, "height": height})
        return width * height

    spied = create_simple_object("Spied", inners=(width_class, height_class), value_type=int, logic=logic)
    calls.clear()

    calculate_value(spied, 5)

    assert calls == [{"width": 5, "height": 3}]


def test_the_logic_is_not_called_when_an_argument_is_refused(width_class, height_class) -> None:
    calls: list[int] = []

    def logic(cls, width, height):
        calls.append(1)
        return width * height

    spied = create_simple_object("Spied", inners=(width_class, height_class), value_type=int, logic=logic)
    calls.clear()

    with pytest.raises(SimpleRuntimeError):
        calculate_value(spied, "x")

    assert calls == []


@pytest.mark.parametrize(
    ("args", "kwargs", "error_name"),
    [
        pytest.param((1, 2, 3), {}, "OBJECT_CALCULATE_TOO_MANY_ARGS_ERROR", id="too-many-positional"),
        pytest.param((1,), {"width": 2}, "OBJECT_CALCULATE_DUPLICATE_ARGUMENT_ERROR", id="given-twice"),
        pytest.param((), {"depth": 1}, "OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR", id="unknown-keyword"),
        pytest.param(("x",), {}, "CONSTANT_VALUE_NOT_OF_TYPE_ERROR", id="invalid-value"),
    ],
)
def test_a_wrong_call_is_refused_with_its_card(area_class, args, kwargs, error_name) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        calculate_value(area_class, *args, **kwargs)

    assert caught.value.error_name == error_name


def test_a_result_that_the_rule_of_the_composite_refuses_is_refused(width_class, height_class) -> None:
    limited = create_simple_object(
        "Limited", inners=(width_class, height_class), value_type=int,
        logic=lambda width, height: width * height, validate=lambda value: value < 100,
    )

    assert calculate_value(limited, 5, 5) == 25
    with pytest.raises(SimpleRuntimeError) as caught:
        calculate_value(limited, 50, 5)

    assert caught.value.error_name == "CONSTANT_VALIDATE_REJECTED_VALUE_ERROR"
