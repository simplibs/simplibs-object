import pytest

from simplibs.object.metadata.composite_class._tools._get_inner_instance_class import _get_inner_instance_class


def test_an_atom_inner_of_a_mutable_composite_gets_the_mutable_atom_class(width_class) -> None:
    assert _get_inner_instance_class(width_class.meta, True) is width_class.meta.atom_class_mutable


def test_an_atom_inner_of_an_immutable_composite_gets_the_immutable_atom_class(width_class) -> None:
    assert _get_inner_instance_class(width_class.meta, False) is width_class.meta.atom_class_immutable


def test_a_composite_inner_of_a_mutable_composite_gets_the_mutable_composite_class(area_class) -> None:
    assert _get_inner_instance_class(area_class.meta, True) is area_class.meta.composite_class_mutable


def test_a_composite_inner_of_an_immutable_composite_gets_the_immutable_composite_class(area_class) -> None:
    assert _get_inner_instance_class(area_class.meta, False) is area_class.meta.composite_class_immutable


@pytest.mark.parametrize("mutable", [True, False])
def test_the_two_kinds_are_different_classes(width_class, area_class, mutable) -> None:
    assert _get_inner_instance_class(width_class.meta, mutable) is not _get_inner_instance_class(area_class.meta, mutable)
