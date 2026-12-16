import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object._methods._process_calculate_value_params import _process_calculate_value_params

# What `Area` (inners `Width` = 2 and `Height` = 3) makes of the arguments.
COMPLETE = [
    # (positional, keywords, the complete dict)
    pytest.param((), {}, {"width": 2, "height": 3}, id="nothing-given"),
    pytest.param((5,), {}, {"width": 5, "height": 3}, id="one-positional"),
    pytest.param((5, 7), {}, {"width": 5, "height": 7}, id="two-positional"),
    pytest.param((), {"height": 7}, {"width": 2, "height": 7}, id="one-keyword"),
    pytest.param((), {"height": 7, "width": 5}, {"width": 5, "height": 7}, id="keywords-in-another-order"),
    pytest.param((5,), {"height": 7}, {"width": 5, "height": 7}, id="positional-then-keyword"),
    pytest.param((None,), {}, {"width": 2, "height": 3}, id="none-positional-takes-the-default"),
    pytest.param((5, None), {}, {"width": 5, "height": 3}, id="none-second-positional"),
    pytest.param((), {"width": None}, {"width": 2, "height": 3}, id="none-keyword-takes-the-default"),
    pytest.param((0,), {}, {"width": 0, "height": 3}, id="zero-is-a-value"),
]

# Refused calls and the card they end in.
REFUSED = [
    pytest.param((1, 2, 3), {}, "OBJECT_CALCULATE_TOO_MANY_ARGS_ERROR", id="too-many-positional"),
    pytest.param((1,), {"width": 2}, "OBJECT_CALCULATE_DUPLICATE_ARGUMENT_ERROR", id="given-twice"),
    pytest.param((None,), {"width": 2}, "OBJECT_CALCULATE_DUPLICATE_ARGUMENT_ERROR", id="none-then-keyword-is-given-twice"),
    pytest.param((), {"depth": 1}, "OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR", id="unknown-keyword"),
    pytest.param((1,), {"depth": 1, "colour": 2}, "OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR", id="unknown-keywords"),
    pytest.param(("x",), {}, "CONSTANT_VALUE_NOT_OF_TYPE_ERROR", id="invalid-positional"),
    pytest.param((), {"height": 1.5}, "CONSTANT_VALUE_NOT_OF_TYPE_ERROR", id="invalid-keyword"),
]


@pytest.mark.parametrize(("args", "kwargs", "expected"), COMPLETE)
def test_every_inner_gets_a_value(area_class, args, kwargs, expected) -> None:
    assert _process_calculate_value_params(area_class, *args, **kwargs) == expected


def test_the_dict_follows_the_order_of_the_inners(area_class) -> None:
    result = _process_calculate_value_params(area_class, height=7, width=5)
    assert list(result) == ["width", "height"]


@pytest.mark.parametrize(("args", "kwargs", "error_name"), REFUSED)
def test_a_wrong_call_is_refused_with_its_card(area_class, args, kwargs, error_name) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        _process_calculate_value_params(area_class, *args, **kwargs)

    assert caught.value.error_name == error_name


def test_the_unknown_keyword_is_refused_even_when_the_rest_is_right(area_class) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        _process_calculate_value_params(area_class, 5, 7, depth=1)

    assert caught.value.error_name == "OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR"

