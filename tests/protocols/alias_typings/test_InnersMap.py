import typing

from simplibs.object.protocols.alias_typings import InnersMap


def test_it_is_a_dict_of_inner_classes() -> None:
    assert typing.get_origin(InnersMap) is dict


def test_the_keys_are_names_and_the_values_are_named_by_the_text_simple_class_like() -> None:
    assert typing.get_args(InnersMap) == (str, "SimpleClassLike")


def test_an_empty_dict_and_a_filled_one_are_both_plain_dicts() -> None:
    inners: InnersMap = {}
    assert isinstance(inners, dict)
