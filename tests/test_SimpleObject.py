import pytest

from simplibs.base.exceptions import SimpleDefinitionError, SimpleInitializationError
from simplibs.constant import SimpleConstant
from simplibs.object import SimpleObject
from simplibs.object.SimpleObjectMetadata import SimpleObjectMetadata
from simplibs.sentinels import UNSET


@pytest.fixture
def made_area(width_class, height_class):
    """A composite written as a class: `Made` of `Width` and `Height`."""

    class Made(SimpleObject):
        _inners = (width_class, height_class)
        _type = int

        @classmethod
        def _logic(cls, width, height):
            return width * height

        @classmethod
        def _decompose(cls, value):
            return value // 3, 3

    return Made


# What the base class is.
def test_it_is_a_constant_class() -> None:
    assert issubclass(SimpleObject, SimpleConstant)


def test_its_metadata_is_processed_by_the_metadata_of_a_composite() -> None:
    assert SimpleObject.__metadata_process__ is SimpleObjectMetadata


def test_it_is_a_core_class_that_cannot_be_instantiated() -> None:
    assert SimpleObject.__core_class__ is True
    assert SimpleObject.__instantiable__ is False


def test_it_cannot_be_called() -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        SimpleObject()

    assert caught.value.error_name == "BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR"


def test_the_type_and_the_inners_are_not_set_on_the_base_class() -> None:
    assert SimpleObject._type is UNSET
    assert SimpleObject._inners is UNSET


# The placeholders that a composite overrides.
def test_the_placeholder_logic_calculates_nothing() -> None:
    assert SimpleObject._logic() is UNSET
    assert SimpleObject._logic(1, 2, a=3) is UNSET


def test_the_placeholder_decompose_splits_nothing() -> None:
    assert SimpleObject._decompose(5) is UNSET


@pytest.mark.parametrize("value", [5, "text", None, [1]])
def test_the_placeholder_rule_accepts_every_value(value) -> None:
    assert SimpleObject._validate(value) is True


# A composite written as a class.
def test_a_composite_written_as_a_class_calculates_its_value(made_area) -> None:
    assert made_area().value == 6


def test_its_inners_are_reachable_and_the_whole_follows_a_change(made_area) -> None:
    area = made_area()

    area.width = 10

    assert (area.width, area.value) == (10, 30)


def test_a_value_assigned_to_it_is_decomposed(made_area) -> None:
    area = made_area()

    area.value = 12

    assert (area.width, area.height) == (4, 3)


def test_it_calculates_a_value_from_values_of_the_inners(made_area) -> None:
    assert made_area.calculate_value(5, 5) == 25
    assert made_area.calculate_value(height=4) == 8


def test_it_decomposes_a_value_into_values_of_the_inners(made_area) -> None:
    assert made_area.decompose_value(15) == (5, 3)


def test_the_two_methods_are_the_functions_of_the_methods_package(area_class) -> None:
    assert area_class.calculate_value(5, 5) == 25
    assert area_class.decompose_value(15) == (5, 3)


# What a child of a composite inherits.
def test_a_child_inherits_the_whole_definition(made_area) -> None:
    class Child(made_area):
        pass

    assert Child().value == 6
    assert Child.decompose_value(15) == (5, 3)


def test_a_child_may_change_the_logic(made_area) -> None:
    class Child(made_area):
        @classmethod
        def _logic(cls, width, height):
            return width * height * 2

        @classmethod
        def _decompose(cls, value):
            return value // 6, 3

    assert Child().value == 12
    assert made_area().value == 6


def test_a_child_that_only_redeclares_the_type_keeps_the_logic(made_area) -> None:
    class Child(made_area):
        _type = int

    assert Child().value == 6
    assert Child.decompose_value(15) == (5, 3)


def test_a_child_that_changes_the_inners_has_to_write_the_logic_again(made_area, width_class, height_class, depth_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:

        class Child(made_area):
            _inners = (width_class, height_class, depth_class)

    assert caught.value.error_name == "CONSTANT_METHOD_PARAMS_MISMATCH_ERROR"


def test_a_direct_child_has_to_write_the_logic(width_class, height_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:

        class Child(SimpleObject):
            _inners = (width_class, height_class)
            _type = int

    assert caught.value.error_name == "OBJECT_METHOD_NOT_DEFINED_ERROR"


def test_a_direct_child_has_to_declare_the_inners(width_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:

        class Child(SimpleObject):
            _type = int

            @classmethod
            def _logic(cls):
                return 1

    assert caught.value.error_name == "OBJECT_INNERS_NOT_DEFINED_ERROR"


def test_a_class_of_the_creator_and_a_class_written_by_hand_agree(area_class, made_area) -> None:
    assert area_class().value == made_area().value
    assert area_class.decompose_value(15) == made_area.decompose_value(15)


@pytest.mark.parametrize("name", ["calculate_value", "decompose_value", "set_inners", "_compose", "init_mixins", "_copy_values", "_clone"])
def test_a_class_may_not_declare_a_name_that_the_composite_keeps_for_itself(width_class, height_class, name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        type(
            "Bad",
            (SimpleObject,),
            {
                "_type": int,
                "_inners": (width_class, height_class),
                "_logic": classmethod(lambda cls, width, height: width * height),
                name: 5,
            },
        )

    assert caught.value.error_name == "BASE_META_RESERVED_ATTRIBUTE_ERROR"
