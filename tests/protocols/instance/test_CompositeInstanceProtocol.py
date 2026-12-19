import typing

from simplibs.constant.protocols import AtomInstanceProtocol
from simplibs.object.protocols.classes import SimpleObjectMembersProtocol
import pytest
from simplibs.object.protocols.instance import CompositeInstanceProtocol


def test_it_extends_the_protocols_of_an_atom_instance_and_the_members_of_a_composite_class() -> None:
    assert CompositeInstanceProtocol.__bases__ == (AtomInstanceProtocol, SimpleObjectMembersProtocol, typing.Protocol)


def test_it_declares_exactly_these_methods() -> None:
    declared = {name for name, value in vars(CompositeInstanceProtocol).items() if callable(value) and (not name.startswith("__") or name == "__getattr__")}
    assert declared == {"_compose", "set_inners", "__getattr__"}


def test_it_is_for_static_typing_only_and_isinstance_refuses(area) -> None:
    with pytest.raises(TypeError):
        isinstance(area, CompositeInstanceProtocol)
