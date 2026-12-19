import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.object import SimpleObject


class Low(SimpleConstant):
    _type = int
    _default = 1


class High(SimpleConstant):
    _type = int
    _default = 5


class Span(SimpleObject):
    _type = int
    _inners = (Low, High)

    @classmethod
    def _logic(cls, low, high):
        return low * 100 + high

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value // 100 < value % 100


def test_several_inners_are_written_at_once() -> None:
    span = Span()

    with pytest.raises(SimpleRuntimeError):
        span.low = 7

    assert span.set_inners(low=7, high=9) is True
    assert (span.low, span.high, span.value) == (7, 9, 709)


def test_nothing_to_change_gives_false() -> None:
    span = Span()

    assert span.set_inners() is False
    assert span.set_inners(low=1) is False


def test_none_stands_for_the_default() -> None:
    span = Span()
    span.set_inners(low=2, high=9)

    span.set_inners(low=None, high=None)

    assert span.value == 105


@pytest.mark.parametrize("changes", [{"low": 20}, {"low": "x"}, {"low": 2, "nope": 1}], ids=["rule", "type", "name"])
def test_a_refused_write_changes_nothing(changes: dict) -> None:
    span = Span()

    with pytest.raises(SimpleRuntimeError):
        span.set_inners(**changes)

    assert (span.low, span.high, span.value) == (1, 5, 105)


def test_an_immutable_composite_has_no_set_inners() -> None:
    assert not hasattr(Span(mutable=False), "set_inners")
