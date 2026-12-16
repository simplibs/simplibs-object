import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.object.metadata.init_processors.methods import verify_classmethod_for_object
from simplibs.sentinels import UNSET


class Core:
    """Stands for `SimpleObject`: the core class that holds the placeholders of the three methods."""

    __core_class__ = True

    @classmethod
    def _logic(cls, *args, **kwargs):
        return UNSET

    @classmethod
    def _decompose(cls, value):
        return UNSET

    @classmethod
    def _validate(cls, value):
        return True


def verify(method_name: str, owner: type) -> tuple:
    return verify_classmethod_for_object(method_name, owner, ("cls", "value"), 1)


def child(**attributes) -> type:
    return type("Child", (Core,), attributes)


def grandchild(parent_attributes=None, **attributes) -> tuple[type, type]:
    parent = child(**(parent_attributes or {}))
    return parent, type("Grandchild", (parent,), attributes)


def logic():
    return classmethod(lambda cls, value: value)


# A class that defines the method itself as a classmethod: it is checked.
@pytest.mark.parametrize("method_name", ["_logic", "_decompose", "_validate"])
def test_a_defined_classmethod_has_to_be_verified(method_name) -> None:
    owner = child(**{method_name: logic()})

    need_validations, method = verify(method_name, owner)

    assert need_validations is True
    assert method == getattr(owner, method_name)


# `_decompose` is optional: a class that does not write it cannot decompose.
def test_an_undefined_decompose_of_a_direct_child_is_allowed() -> None:
    assert verify("_decompose", child()) == (False, UNSET)


def test_an_undefined_decompose_below_a_class_that_has_none_is_allowed() -> None:
    _, owner = grandchild()

    assert verify("_decompose", owner) == (False, UNSET)


# `_validate` is optional too: the placeholder of the core class accepts everything.
def test_an_undefined_validate_of_a_direct_child_uses_the_placeholder() -> None:
    owner = child()

    need_validations, method = verify("_validate", owner)

    assert need_validations is False
    assert method.__func__ is Core.__dict__["_validate"].__func__


# `_logic` has to be written by a direct child of the core class.
def test_an_undefined_logic_of_a_direct_child_is_refused() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify("_logic", child())

    assert caught.value.error_name == "OBJECT_METHOD_NOT_DEFINED_ERROR"


# A deeper class inherits the method of its parent.
@pytest.mark.parametrize("method_name", ["_logic", "_decompose", "_validate"])
def test_an_inherited_method_is_used_as_it_is(method_name) -> None:
    parent, owner = grandchild({method_name: logic()})

    need_validations, method = verify(method_name, owner)

    assert need_validations is False
    assert method.__func__ is parent.__dict__[method_name].__func__
    assert method_name not in vars(owner)


@pytest.mark.parametrize("declared", ["_inners", "_type"])
@pytest.mark.parametrize("method_name", ["_logic", "_decompose"])
def test_a_class_that_changes_what_the_method_depends_on_gets_a_copy_to_verify(method_name, declared) -> None:
    parent, owner = grandchild({method_name: logic()}, **{declared: object()})

    need_validations, method = verify(method_name, owner)

    assert need_validations is True
    assert method_name in vars(owner)
    assert method.__self__ is owner
    assert method.__func__ is not parent.__dict__[method_name].__func__


def test_the_copy_is_the_method_of_the_class_afterwards() -> None:
    _, owner = grandchild({"_logic": logic()}, _inners=())

    _, method = verify("_logic", owner)

    assert getattr(owner, "_logic") == method


def test_the_parent_keeps_its_own_method_when_the_child_gets_a_copy() -> None:
    parent, owner = grandchild({"_logic": logic()}, _type=int)
    original = parent.__dict__["_logic"].__func__

    verify("_logic", owner)

    assert parent.__dict__["_logic"].__func__ is original


# Anything else the class writes is wrong and ends in the card of the check that finds it.
@pytest.mark.parametrize("method_name", ["_logic", "_decompose", "_validate"])
def test_a_method_that_is_not_callable_is_refused(method_name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify(method_name, child(**{method_name: 5}))

    assert caught.value.error_name == "CONSTANT_METHOD_NOT_CALLABLE_ERROR"


@pytest.mark.parametrize("method_name", ["_logic", "_decompose", "_validate"])
@pytest.mark.parametrize("wrong", [lambda cls, value: value, staticmethod(lambda value: value)], ids=["plain-function", "staticmethod"])
def test_a_method_that_is_not_a_classmethod_is_refused(method_name, wrong) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        verify(method_name, child(**{method_name: wrong}))

    assert caught.value.error_name == "CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR"


def test_the_card_shows_the_structure_with_the_expected_parameters() -> None:
    owner = child(_logic=lambda cls, value: value)

    with pytest.raises(SimpleDefinitionError) as caught:
        verify_classmethod_for_object("_logic", owner, ("cls", "width", "height"), 2)

    assert "    def _logic(cls, width, *, height):" in caught.value.how_to_fix
