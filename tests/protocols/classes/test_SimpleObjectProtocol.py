import typing

import pytest

from simplibs.constant.protocols import SimpleConstantMembersProtocol, SimpleConstantProtocol
from simplibs.object.protocols.classes import SimpleObjectMembersProtocol, SimpleObjectProtocol

CLASSMETHODS = {"_logic", "_decompose", "calculate_value", "decompose_value"}
ANNOTATED = {"_inners", "__mro__", "meta"}


def test_it_is_the_members_of_a_composite_class_together_with_the_protocol_of_a_constant_class() -> None:
    assert SimpleObjectProtocol.__bases__ == (SimpleObjectMembersProtocol, SimpleConstantProtocol, typing.Protocol)


def test_the_members_extend_the_members_of_a_constant_class() -> None:
    assert SimpleObjectMembersProtocol.__bases__ == (SimpleConstantMembersProtocol, typing.Protocol)


def test_it_declares_exactly_these_classmethods() -> None:
    declared = {name for name, value in vars(SimpleObjectMembersProtocol).items() if isinstance(value, classmethod) and not name.startswith("__")}
    assert declared == CLASSMETHODS


def test_it_declares_exactly_these_attributes() -> None:
    assert set(SimpleObjectMembersProtocol.__annotations__) == ANNOTATED


def test_a_composite_class_has_the_shape(area_class) -> None:
    assert isinstance(area_class, SimpleObjectProtocol)


@pytest.mark.parametrize("make_shape", [lambda: object(), lambda: 5, lambda: int], ids=["object", "int value", "int class"])
def test_what_is_not_a_composite_class_has_not_the_shape(make_shape) -> None:
    assert not isinstance(make_shape(), SimpleObjectProtocol)


def test_an_atom_class_has_not_the_shape(width_class) -> None:
    assert not isinstance(width_class, SimpleObjectProtocol)
