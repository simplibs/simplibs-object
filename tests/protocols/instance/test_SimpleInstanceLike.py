from simplibs.object import protocols
from simplibs.object.protocols.instance import SimpleInstanceLike, SimpleObjectInstanceProtocol


def test_it_is_another_name_for_simpleobjectinstanceprotocol() -> None:
    assert SimpleInstanceLike is SimpleObjectInstanceProtocol


def test_the_root_of_the_protocols_hands_out_the_same_object() -> None:
    assert protocols.SimpleInstanceLike is SimpleInstanceLike
