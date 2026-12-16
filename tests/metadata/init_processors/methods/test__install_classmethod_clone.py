import pytest

from simplibs.object.metadata.init_processors.methods._install_classmethod_clone import _install_classmethod_clone


class Parent:
    @classmethod
    def method(cls, value: int = 1) -> tuple:
        return cls.__name__, value


@pytest.fixture
def child() -> type:
    return type("Child", (Parent,), {})


def test_the_class_gets_a_method_of_its_own(child) -> None:
    _install_classmethod_clone(child, "method", child.method)

    assert isinstance(child.__dict__["method"], classmethod)


def test_it_returns_the_method_bound_to_the_class(child) -> None:
    result = _install_classmethod_clone(child, "method", child.method)

    assert result.__self__ is child
    assert result == child.method


def test_the_method_that_it_returns_works_on_the_class(child) -> None:
    result = _install_classmethod_clone(child, "method", child.method)

    assert result(5) == ("Child", 5)


def test_the_function_of_the_class_is_a_copy_and_the_parent_keeps_its_own(child) -> None:
    original = Parent.__dict__["method"].__func__

    _install_classmethod_clone(child, "method", child.method)

    assert child.__dict__["method"].__func__ is not original
    assert Parent.__dict__["method"].__func__ is original


def test_a_change_of_the_installed_copy_does_not_touch_the_parent(child) -> None:
    result = _install_classmethod_clone(child, "method", child.method)

    result.__func__.__defaults__ = (99,)

    assert Parent.method() == ("Parent", 1)
    assert child.method() == ("Child", 99)
