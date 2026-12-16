from simplibs.object import protocols
from simplibs.object.protocols.metadata import SimpleMetadataLike, SimpleObjectMetadataProtocol


def test_it_is_another_name_for_simpleobjectmetadataprotocol() -> None:
    assert SimpleMetadataLike is SimpleObjectMetadataProtocol


def test_the_root_of_the_protocols_hands_out_the_same_object() -> None:
    assert protocols.SimpleMetadataLike is SimpleMetadataLike
