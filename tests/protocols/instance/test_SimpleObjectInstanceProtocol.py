import typing

from simplibs.base.protocols import SimpleInstanceBaseProtocol
from simplibs.object.protocols.instance import CompositeInstanceProtocol, SimpleObjectInstanceProtocol


def test_it_extends_the_composite_instance_and_the_base_markers() -> None:
    assert SimpleObjectInstanceProtocol.__bases__ == (CompositeInstanceProtocol, SimpleInstanceBaseProtocol, typing.Protocol)


def test_it_adds_no_member_of_its_own() -> None:
    own = {name for name, value in vars(SimpleObjectInstanceProtocol).items() if callable(value) and not name.startswith("__")}
    assert own == set()
    assert not getattr(SimpleObjectInstanceProtocol, "__annotations__", {})


def test_it_can_be_checked_at_run_time_and_an_object_has_not_the_shape() -> None:
    assert not isinstance(object(), SimpleObjectInstanceProtocol)
