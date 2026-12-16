import pytest

from simplibs.object.metadata.init_processors.methods._clone_classmethod import _clone_classmethod


class Source:
    factor = 10

    @classmethod
    def method(cls, first: int, second: int = 2, *, third: int = 3) -> tuple:
        return first, second, third, cls.factor


Source.method.__func__.marker = "kept"


def make_holder() -> type:
    return type("Holder", (), {"factor": 20, "method": _clone_classmethod(Source.method)})


def test_it_gives_a_classmethod() -> None:
    assert isinstance(_clone_classmethod(Source.method), classmethod)


def test_the_function_is_a_new_one_with_the_same_name() -> None:
    clone = _clone_classmethod(Source.method)

    assert clone.__func__ is not Source.method.__func__
    assert clone.__func__.__name__ == "method"


def test_the_copy_does_the_same_work_on_the_class_that_holds_it() -> None:
    assert make_holder().method(1, 2, third=3) == (1, 2, 3, 20)


def test_the_defaults_are_left_out() -> None:
    func = _clone_classmethod(Source.method).__func__

    assert func.__defaults__ is None
    assert func.__kwdefaults__ is None


def test_without_its_defaults_the_copy_wants_every_argument() -> None:
    with pytest.raises(TypeError):
        make_holder().method(1)


def test_the_annotations_are_a_copy_of_the_annotations() -> None:
    original = Source.method.__func__
    func = _clone_classmethod(Source.method).__func__

    assert func.__annotations__ == original.__annotations__
    assert func.__annotations__ is not original.__annotations__


def test_the_attributes_of_the_function_are_copied() -> None:
    assert _clone_classmethod(Source.method).__func__.marker == "kept"


def test_a_change_of_the_copy_does_not_touch_the_original() -> None:
    func = _clone_classmethod(Source.method).__func__

    func.__defaults__ = (7,)
    func.__annotations__["first"] = str
    func.marker = "changed"

    original = Source.method.__func__
    assert original.__defaults__ == (2,)
    assert original.__annotations__["first"] is int
    assert original.marker == "kept"


def test_a_method_without_attributes_is_copied_as_well() -> None:
    class Plain:
        @classmethod
        def method(cls) -> int:
            return 1

    assert _clone_classmethod(Plain.method).__func__.__dict__ == {}
