from simplibs.constant.protocols import SimpleConstantInstanceProtocol
from simplibs.object import protocols
from simplibs.object.protocols.instance import SimpleInstanceType


def test_it_is_the_protocol_of_the_constant_layer_under_another_name() -> None:
    assert SimpleInstanceType is SimpleConstantInstanceProtocol


def test_the_root_of_the_protocols_hands_out_the_same_object() -> None:
    assert protocols.SimpleInstanceType is SimpleInstanceType
