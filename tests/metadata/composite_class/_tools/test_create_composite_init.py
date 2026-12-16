import pytest

from simplibs.object.metadata.composite_class._tools import create_composite_init


def build(volume_class, *, mutable: bool):
    meta = volume_class.meta
    composite_class = meta.composite_class_mutable if mutable else meta.composite_class_immutable
    instance = object.__new__(composite_class)
    create_composite_init(meta, "Made", mutable=mutable)(instance)
    return instance


def test_the_initializer_has_the_name_of_a_method_of_the_made_class(volume_class) -> None:
    init = create_composite_init(volume_class.meta, "Made")

    assert init.__name__ == "__init__"
    assert init.__qualname__ == "Made.__init__"
    assert init.__annotations__ == {"return": None}


def test_it_builds_every_inner_with_its_default(volume_class) -> None:
    volume = build(volume_class, mutable=True)

    assert (volume.area, volume.area_instance.width, volume.area_instance.height, volume.depth) == (6, 2, 3, 2)


def test_it_links_every_inner_to_its_owner(volume_class) -> None:
    volume = build(volume_class, mutable=True)

    assert volume._area._owner is volume
    assert volume._depth._owner is volume
    assert volume._area._width._owner is volume._area


def test_it_initializes_the_atom_part_of_the_composite_itself(volume_class) -> None:
    volume = build(volume_class, mutable=True)

    assert volume._value == 12


@pytest.mark.parametrize("mutable", [True, False])
def test_the_inners_are_of_the_kind_of_the_composite(volume_class, mutable) -> None:
    volume = build(volume_class, mutable=mutable)
    area_meta = volume_class.meta.inners[0].meta
    depth_meta = volume_class.meta.inners[1].meta

    expected_area = area_meta.composite_class_mutable if mutable else area_meta.composite_class_immutable
    expected_depth = depth_meta.atom_class_mutable if mutable else depth_meta.atom_class_immutable
    assert type(volume._area) is expected_area
    assert type(volume._depth) is expected_depth
