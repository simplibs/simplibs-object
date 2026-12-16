from simplibs.object.metadata.composite_class._tools import create_recalculate_inners


def test_the_method_has_the_name_of_a_method_of_the_made_class(volume_class) -> None:
    method = create_recalculate_inners(volume_class.meta, "Made")

    assert method.__name__ == "_recalculate_inners"
    assert method.__qualname__ == "Made._recalculate_inners"
    assert method.__annotations__ == {"return": None}


def test_it_pushes_the_value_of_the_composite_down_into_its_inners(area_class, area) -> None:
    area._value = 12

    create_recalculate_inners(area_class.meta, "Made")(area)

    assert (area.width, area.height) == (4, 3)


def test_it_goes_on_into_the_inner_composites(volume_class, volume) -> None:
    volume._value = 24

    create_recalculate_inners(volume_class.meta, "Made")(volume)

    assert (volume.area, volume.area_instance.width, volume.area_instance.height, volume.depth) == (12, 4, 3, 2)


def test_it_does_not_recalculate_the_composite_itself(volume_class, volume) -> None:
    # 25 decomposes into 12 and 2, which would make 24: the composite keeps what it was given.
    volume._value = 25

    create_recalculate_inners(volume_class.meta, "Made")(volume)

    assert volume._value == 25
    assert volume.area == 12
