from simplibs.object import protocols
from simplibs.object.protocols.classes import SimpleClassLike, SimpleObjectProtocol


def test_it_is_another_name_for_simpleobjectprotocol() -> None:
    assert SimpleClassLike is SimpleObjectProtocol


def test_the_root_of_the_protocols_hands_out_the_same_object() -> None:
    assert protocols.SimpleClassLike is SimpleClassLike
