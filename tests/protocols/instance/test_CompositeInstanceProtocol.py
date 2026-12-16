import typing

from simplibs.constant.protocols import AtomInstanceProtocol
from simplibs.object.protocols.classes import SimpleObjectProtocol
from simplibs.object.protocols.instance import CompositeInstanceProtocol


def test_it_extends_the_protocols_of_an_atom_instance_and_of_a_composite_class() -> None:
    assert CompositeInstanceProtocol.__bases__ == (AtomInstanceProtocol, SimpleObjectProtocol, typing.Protocol)


def test_it_declares_exactly_these_methods() -> None:
    declared = {name for name, value in vars(CompositeInstanceProtocol).items() if callable(value) and (not name.startswith("__") or name == "__getattr__")}
    assert declared == {"_recalculate_self", "_recalculate_inners", "__getattr__"}


def test_it_can_be_checked_at_run_time_and_an_object_has_not_the_shape() -> None:
    assert not isinstance(object(), CompositeInstanceProtocol)
