import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object import create_simple_object
from simplibs.object._methods import decompose_value

DECOMPOSED = [
    # (the value, what `_decompose` of Area gives)
    pytest.param(15, (5, 3), id="a-value"),
    pytest.param(0, (0, 3), id="zero"),
    pytest.param(-9, (-3, 3), id="negative"),
]


@pytest.mark.parametrize(("value", "expected"), DECOMPOSED)
def test_it_gives_what_the_decompose_gives(area_class, value, expected) -> None:
    assert decompose_value(area_class, value) == expected


def test_the_method_of_the_class_is_this_function(area_class) -> None:
    assert area_class.decompose_value(15) == decompose_value(area_class, 15) == (5, 3)


def test_a_composite_without_decompose_refuses(width_class, height_class) -> None:
    plain = create_simple_object("Plain", inners=(width_class, height_class), value_type=int, logic=lambda width, height: width * height)

    with pytest.raises(SimpleRuntimeError) as caught:
        decompose_value(plain, 15)

    assert caught.value.error_name == "OBJECT_COMPOSITE_NOT_DECOMPOSEABLE_ERROR"


def test_a_composite_with_an_inner_that_cannot_decompose_refuses(width_class, height_class) -> None:
    plain = create_simple_object("Plain", inners=(width_class, height_class), value_type=int, logic=lambda width, height: width * height)
    outer = create_simple_object(
        "Outer",
        inners=(plain, width_class),
        value_type=int,
        logic=lambda plain, width: plain * width,
        decompose=lambda value: (value // 2, 2),
    )

    with pytest.raises(SimpleRuntimeError) as caught:
        decompose_value(outer, 12)

    assert caught.value.error_name == "OBJECT_COMPOSITE_NOT_DECOMPOSEABLE_ERROR"


@pytest.mark.parametrize("value", ["x", 1.5, None, [15]], ids=["text", "float", "none", "list"])
def test_a_value_of_another_type_is_refused(area_class, value) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        decompose_value(area_class, value)

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_OF_TYPE_ERROR"


def test_the_decompose_is_not_called_for_a_refused_value(width_class, height_class) -> None:
    calls: list[int] = []

    def decompose(cls, value):
        calls.append(value)
        return (value // 3, 3)

    spied = create_simple_object(
        "Spied",
        inners=(width_class, height_class),
        value_type=int,
        logic=lambda width, height: width * height,
        decompose=decompose,
    )
    calls.clear()

    with pytest.raises(SimpleRuntimeError):
        decompose_value(spied, "x")

    assert calls == []


@pytest.mark.parametrize(
    "wrong_shape",
    [lambda value: [value // 3, 3], lambda value: (value,), lambda value: (1, 2, 3), lambda value: None],
    ids=["list", "too-short", "too-long", "none"],
)
def test_a_decompose_that_returns_the_wrong_shape_is_refused(width_class, height_class, wrong_shape) -> None:
    # The dry run at the creation of the class gets the right shape (for 6); every other value gets the wrong one.
    def decompose(cls, value):
        return (value // 3, 3) if value == 6 else wrong_shape(value)

    odd = create_simple_object(
        "Odd",
        inners=(width_class, height_class),
        value_type=int,
        logic=lambda width, height: width * height,
        decompose=decompose,
    )

    with pytest.raises(SimpleRuntimeError) as caught:
        decompose_value(odd, 9)

    assert caught.value.error_name == "OBJECT_DECOMPOSE_RESULT_ERROR"
