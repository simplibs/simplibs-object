import typing

from simplibs.object.protocols.alias_typings import InnersTuple


def test_it_is_a_tuple_of_inner_classes() -> None:
    assert typing.get_origin(InnersTuple) is tuple


def test_it_is_of_any_length_and_its_items_are_named_by_the_text_simple_class_like() -> None:
    assert typing.get_args(InnersTuple) == ("SimpleClassLike", Ellipsis)
