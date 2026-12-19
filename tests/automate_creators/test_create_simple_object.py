import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant import SimpleConstant
from simplibs.object import SimpleObject, create_simple_object


def refused(call) -> str:
    with pytest.raises(SimpleDefinitionError) as caught:
        call()
    return caught.value.error_name


# Without inners: a constant.
def test_without_inners_it_makes_a_constant_class() -> None:
    result = create_simple_object("Width", default=2)

    assert result.__name__ == "Width"
    assert result.__bases__ == (SimpleConstant,)
    assert result().value == 2


def test_the_constant_takes_its_type_from_the_default_unless_it_is_given() -> None:
    assert create_simple_object("Width", default=2).meta.value_type is int
    assert create_simple_object("Ratio", default=2, value_type=float | int).meta.value_type == float | int


def test_the_constant_may_have_a_rule() -> None:
    result = create_simple_object("Width", default=2, value_type=int, validate=lambda value: value >= 0)

    assert result.validate(5, return_bool=True) is True
    assert result.validate(-1, return_bool=True) is False


def test_a_constant_without_a_default_is_refused() -> None:
    assert refused(lambda: create_simple_object("Width")) == "CONSTANT_CREATOR_DEFAULT_MISSING_ERROR"


@pytest.mark.parametrize("logic", [lambda: 1, None, 5], ids=["lambda", "none", "number"])
def test_a_constant_that_gets_a_logic_is_refused(logic) -> None:
    assert refused(lambda: create_simple_object("Width", default=1, logic=logic)) == "OBJECT_CREATOR_CONSTANT_HAS_NOT_LOGIC_ERROR"


@pytest.mark.parametrize("decompose", [lambda value: (value,), None, 5], ids=["lambda", "none", "number"])
def test_a_constant_that_gets_a_decompose_is_refused(decompose) -> None:
    assert refused(lambda: create_simple_object("Width", default=1, decompose=decompose)) == "OBJECT_CREATOR_CONSTANT_HAS_NOT_DECOMPOSE_ERROR"


# With inners: a composite.
def test_with_inners_it_makes_a_composite_class(width_class, height_class) -> None:
    result = create_simple_object("Area", inners=(width_class, height_class), logic=lambda width, height: width * height)

    assert result.__name__ == "Area"
    assert result.__bases__ == (SimpleObject,)
    assert result().value == 6


def test_the_composite_gets_all_that_the_creator_of_the_class_gets(width_class, height_class) -> None:
    result = create_simple_object(
        "Area",
        inners=(width_class, height_class),
        value_type=int,
        validate=lambda value: value > 0,
        logic=lambda width, height: width * height,
        decompose=lambda value: (value // 3, 3),
    )

    assert result.validate(-1, return_bool=True) is False
    assert result.decompose_value(15) == (5, 3)


@pytest.mark.parametrize("default", [5, 0, None, "x"], ids=["number", "zero", "none", "text"])
def test_a_composite_that_gets_a_default_is_refused(width_class, default) -> None:
    call = lambda: create_simple_object("Area", default=default, inners=(width_class,), logic=lambda width: width)

    assert refused(call) == "OBJECT_CREATOR_COMPOSITE_HAS_NOT_DEFAULT_ERROR"


def test_a_composite_without_a_logic_is_refused(width_class) -> None:
    assert refused(lambda: create_simple_object("Area", inners=(width_class,))) == "OBJECT_CREATOR_COMPOSITE_HAS_LOGIC_ERROR"


def test_inners_set_to_none_are_a_composite_without_inners(width_class) -> None:
    assert refused(lambda: create_simple_object("Area", inners=None, logic=lambda: 1)) == "OBJECT_CREATOR_COMPOSITE_HAS_INNERS_ERROR"


# The class or an instance.
def test_by_default_it_gives_the_class(width_class, height_class) -> None:
    assert isinstance(create_simple_object("Area", inners=(width_class, height_class), logic=lambda width, height: width), type)


def test_it_can_give_an_instance_of_a_constant() -> None:
    instance = create_simple_object("Width", default=2, return_instance=True)

    assert not isinstance(instance, type)
    assert instance.value == 2


def test_it_can_give_an_instance_of_a_composite(width_class, height_class) -> None:
    instance = create_simple_object(
        "Area", inners=(width_class, height_class), logic=lambda width, height: width * height, return_instance=True
    )

    instance.width = 10

    assert (instance.value, instance.width) == (30, 10)


def test_an_instance_can_be_immutable(width_class, height_class) -> None:
    instance = create_simple_object(
        "Area", inners=(width_class, height_class), logic=lambda width, height: width * height, return_instance=True, mutable=False
    )

    assert instance.value == 6
    with pytest.raises(AttributeError):
        instance.width = 10


def test_an_instance_can_be_an_atom(width_class, height_class) -> None:
    instance = create_simple_object(
        "Area", inners=(width_class, height_class), logic=lambda width, height: width * height, return_instance=True, as_atom=True
    )

    assert instance.value == 6
    assert not hasattr(instance, "width")


def test_a_composite_instance_has_the_inners(width_class, height_class) -> None:
    instance = create_simple_object(
        "Area", inners=(width_class, height_class), logic=lambda width, height: width * height, return_instance=True
    )

    assert hasattr(instance, "width")
    assert hasattr(instance, "height_instance")


def test_the_options_of_an_instance_are_ignored_when_the_class_is_wanted(width_class, height_class) -> None:
    result = create_simple_object(
        "Area", inners=(width_class, height_class), logic=lambda width, height: width, mutable=False, as_atom=True
    )

    assert isinstance(result, type)
    assert result().width == 2



# The module of the class.
@pytest.mark.parametrize("kind", ["constant", "composite"])
def test_the_module_can_be_named_for_a_constant_and_for_a_composite(width_class, height_class, kind) -> None:
    if kind == "constant":
        result = create_simple_object("Plain", default=1, value_type=int, module="my.package")
    else:
        result = create_simple_object(
            "Area", inners=(width_class, height_class), value_type=int, logic=lambda width, height: width * height, module="my.package"
        )

    assert result.__module__ == "my.package"


def test_without_a_module_the_class_belongs_to_the_caller() -> None:
    assert create_simple_object("Plain", default=1, value_type=int).__module__ == __name__
