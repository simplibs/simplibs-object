import typing

from simplibs.constant.protocols import SimpleConstantMetadataProtocol
from simplibs.object.protocols.metadata import SimpleObjectMetadataProtocol

ANNOTATED = {
    "inners",
    "logic",
    "decompose",
    "inners_params_name",
    "inners_map",
    "is_decomposeable",
    "names_unique",
    "_composite_class_mutable",
    "_composite_class_immutable",
}
PROPERTIES = {"composite_class_mutable", "composite_class_immutable"}


def test_it_extends_the_protocol_of_the_metadata_of_a_constant() -> None:
    assert SimpleObjectMetadataProtocol.__bases__ == (SimpleConstantMetadataProtocol, typing.Protocol)


def test_it_declares_exactly_these_attributes() -> None:
    assert set(SimpleObjectMetadataProtocol.__annotations__) == ANNOTATED


def test_it_declares_exactly_these_properties() -> None:
    declared = {name for name, value in vars(SimpleObjectMetadataProtocol).items() if isinstance(value, property)}
    assert declared == PROPERTIES


def test_the_metadata_of_a_composite_class_has_the_shape(area_class) -> None:
    assert isinstance(area_class.meta, SimpleObjectMetadataProtocol)


def test_the_metadata_of_an_atom_class_has_not_the_shape(width_class) -> None:
    assert not isinstance(width_class.meta, SimpleObjectMetadataProtocol)


def test_an_object_has_not_the_shape() -> None:
    assert not isinstance(object(), SimpleObjectMetadataProtocol)
