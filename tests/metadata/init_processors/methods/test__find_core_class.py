from simplibs.constant import SimpleConstant
from simplibs.object import SimpleObject
from simplibs.object.metadata.init_processors.methods._find_core_class import _find_core_class


class Core:
    __core_class__ = True


class Middle(Core):
    pass


class MiddleCore(Middle):
    __core_class__ = True


class Leaf(MiddleCore):
    pass


def test_it_finds_the_core_class_in_the_mro() -> None:
    assert _find_core_class(Middle) is Core


def test_the_core_class_finds_itself() -> None:
    assert _find_core_class(Core) is Core


def test_it_gives_the_nearest_of_two_core_classes() -> None:
    assert _find_core_class(Leaf) is MiddleCore


def test_the_mark_of_a_parent_is_not_the_mark_of_the_child() -> None:
    assert "__core_class__" not in vars(Middle)
    assert _find_core_class(Middle) is not Middle


def test_the_core_class_of_a_composite_is_simple_object(area_class) -> None:
    assert _find_core_class(area_class) is SimpleObject


def test_the_core_class_of_an_atom_is_simple_constant(width_class) -> None:
    assert _find_core_class(width_class) is SimpleConstant
