from simplibs.constant.protocols import SimpleConstantProtocol
from simplibs.object import protocols
from simplibs.object.protocols.classes import SimpleClassType


def test_it_is_the_protocol_of_the_constant_layer_under_another_name() -> None:
    assert SimpleClassType is SimpleConstantProtocol


def test_the_root_of_the_protocols_hands_out_the_same_object() -> None:
    assert protocols.SimpleClassType is SimpleClassType
