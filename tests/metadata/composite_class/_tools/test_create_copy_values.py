import copy

from simplibs.object.metadata.composite_class._tools import create_copy_values


def test_the_function_is_named_after_the_class_it_is_made_for(area_class) -> None:
    assert create_copy_values(area_class.meta, "AreaBase").__qualname__ == "AreaBase._copy_values"


def test_it_takes_over_the_value_the_lock_and_the_values_of_the_inners(area_class, volume_class, area) -> None:
    source = area_class()
    source._width._value = 7
    source._value = 21
    source._height._locked = True
    source._locked = True

    area._copy_values(source, None)

    assert (area.value, area.width, area.height) == (21, 7, 3)
    assert area._locked is True and area._height._locked is True and area._width._locked is False


def test_a_shallow_copy_shares_the_value_and_a_deep_copy_does_not(area_class) -> None:
    class Box:
        pass

    inner_holder = area_class()
    inner_holder._value = Box()  # a value the copy is made of
    shallow = copy.copy(inner_holder)
    deep = copy.deepcopy(inner_holder)

    assert shallow._value is inner_holder._value
    assert deep._value is not inner_holder._value


def test_a_copy_of_a_tree_has_its_own_inners_that_belong_to_it(volume) -> None:
    clone = copy.deepcopy(volume)

    assert clone.value == volume.value
    assert clone.area_instance is not volume.area_instance
    assert clone.area_instance.owner is clone
    assert clone.area_instance.width_instance.owner is clone.area_instance


def test_a_copy_is_independent_of_the_original(volume) -> None:
    clone = copy.copy(volume)

    clone.area_instance.width = 10

    assert (volume.area_instance.width, volume.value) == (2, 12)
    assert clone.value == 60


def test_both_variants_of_the_composite_copy(area_class) -> None:
    for mutable in (True, False):
        instance = area_class(mutable=mutable)
        assert copy.deepcopy(instance).value == 6
