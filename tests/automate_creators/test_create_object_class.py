import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant import SimpleConstant
from simplibs.object import SimpleObject, create_object_class, create_simple_object
from simplibs.sentinels import UNSET


def refused(call) -> str:
    with pytest.raises(SimpleDefinitionError) as caught:
        call()
    return caught.value.error_name


# What the class is.
def test_it_makes_a_named_subclass_of_simple_object(width_class, height_class) -> None:
    result = create_object_class("Area", (width_class, height_class), lambda width, height: width * height)

    assert result.__name__ == "Area"
    assert result.__bases__ == (SimpleObject,)
    assert issubclass(result, SimpleConstant)


def test_the_class_keeps_the_inners_in_order(width_class, height_class) -> None:
    result = create_object_class("Area", (height_class, width_class), lambda height, width: height - width)

    assert result._inners == (height_class, width_class)
    assert result.meta.inners_params_name == ("height", "width")


def test_the_class_calculates_its_value(width_class, height_class) -> None:
    result = create_object_class("Area", (width_class, height_class), lambda width, height: width * height)

    assert result().value == 6
    assert result.calculate_value(4, 5) == 20


# The logic.
def test_a_lambda_takes_one_parameter_per_inner_whatever_their_names(width_class, height_class) -> None:
    result = create_object_class("Area", (width_class, height_class), lambda first, second: first - second)

    assert result.calculate_value(5, 2) == 3
    assert result.calculate_value(width=5, height=2) == 3


def test_a_named_function_takes_the_class_and_the_inners_by_name(width_class, height_class) -> None:
    def logic(cls, width, height):
        return width + height

    assert create_object_class("Area", (width_class, height_class), logic).calculate_value(2, 3) == 5


@pytest.mark.parametrize("value_type", [UNSET, int], ids=["type-inferred", "type-given"])
def test_a_named_function_without_the_class_works_like_a_lambda(width_class, height_class, value_type) -> None:
    def logic(width, height):
        return width + height

    result = create_object_class("Area", (width_class, height_class), logic, value_type=value_type)

    assert result.calculate_value(2, 3) == 5
    assert result().value == 5


def test_a_function_with_the_class_is_taken_as_the_full_form(width_class, height_class) -> None:
    def logic(cls, width, height):
        return width * height

    assert create_object_class("Area", (width_class, height_class), logic)().value == 6


# The type of the value.
@pytest.mark.parametrize(
    ("logic", "expected_type"),
    [
        (lambda width, height: width * height, int),
        (lambda width, height: width / height, float),
        (lambda width, height: f"{width}x{height}", str),
        (lambda width, height: [width, height], list),
    ],
    ids=["int", "float", "str", "list"],
)
def test_the_type_is_the_type_of_what_the_logic_calculates_from_the_defaults(width_class, height_class, logic, expected_type) -> None:
    assert create_object_class("Result", (width_class, height_class), logic).meta.value_type is expected_type


def test_a_given_type_is_used_instead_of_the_calculated_one(width_class, height_class) -> None:
    result = create_object_class("Ratio", (width_class, height_class), lambda width, height: width / height, value_type=float | int)

    assert result.meta.value_type == float | int


def test_a_given_type_that_does_not_fit_what_the_logic_gives_is_refused(width_class, height_class) -> None:
    call = lambda: create_object_class("Area", (width_class, height_class), lambda width, height: width * height, value_type=float)

    assert refused(call) == "CONSTANT_METHOD_RETURN_TYPE_ERROR"


def test_a_logic_that_fails_with_the_defaults_cannot_give_the_type(width_class, height_class) -> None:
    call = lambda: create_object_class("Area", (width_class, height_class), lambda width, height: width / 0)

    assert refused(call) == "OBJECT_CREATOR_CALCULATE_DEFAULT_FAILED_ERROR"


@pytest.mark.parametrize("value_type", [UNSET, int], ids=["type-inferred", "type-given"])
def test_a_logic_with_the_wrong_number_of_parameters_is_refused_by_its_own_card(width_class, height_class, value_type) -> None:
    call = lambda: create_object_class("Area", (width_class, height_class), lambda only_one: only_one, value_type=value_type)

    assert refused(call) == "OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR"


def test_the_card_of_a_logic_names_the_class_that_is_created(width_class, height_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_object_class("Surface", (width_class, height_class), lambda only_one: only_one)

    assert "composite 'Surface'" in caught.value.problem
    assert "'(cls, width, height)'" in caught.value.expected


def test_the_card_of_a_decompose_names_the_class_that_is_created(width_class, height_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_object_class("Surface", (width_class, height_class), lambda width, height: width * height, decompose=lambda: (1, 1))

    assert "composite 'Surface'" in caught.value.problem


@pytest.mark.parametrize("logic", [5, "width * height", object()], ids=["number", "text", "object"])
def test_a_logic_that_is_not_callable_is_refused_by_its_own_card(width_class, height_class, logic) -> None:
    assert refused(lambda: create_object_class("Area", (width_class, height_class), logic)) == "OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR"


def test_an_inner_that_is_named_logic_is_refused_because_its_attribute_is_reserved() -> None:
    logic_class = create_simple_object("Logic", default=4, value_type=int)

    assert refused(lambda: create_object_class("Doubled", (logic_class,), lambda value: value * 2)) == "OBJECT_INNERS_NAME_RESERVED_ERROR"


def test_an_inner_that_is_named_cls_is_refused() -> None:
    cls_class = create_simple_object("Cls", default=4, value_type=int)

    assert refused(lambda: create_object_class("Doubled", (cls_class,), lambda value: value * 2)) == "OBJECT_CREATOR_INNER_NAME_RESERVED_ERROR"


def test_a_rule_that_fails_with_the_defaults_is_refused_also_when_the_type_is_given(width_class, height_class) -> None:
    call = lambda: create_object_class("Area", (width_class, height_class), lambda width, height: width / 0, value_type=int)

    assert refused(call) == "CONSTANT_METHOD_DRY_RUN_RAISED_ERROR"


# The rule and the decomposition.
def test_a_lambda_rule_decides_what_the_value_may_be(width_class, height_class) -> None:
    result = create_object_class("Area", (width_class, height_class), lambda width, height: width * height, validate=lambda value: value > 0)

    assert result.validate(5, return_bool=True) is True
    assert result.validate(-5, return_bool=True) is False


def test_a_named_rule_decides_what_the_value_may_be(width_class, height_class) -> None:
    def rule(cls, value, *, return_bool=False):
        return value > 0

    result = create_object_class("Area", (width_class, height_class), lambda width, height: width * height, validate=rule)

    assert result.validate(5, return_bool=True) is True
    assert result.validate(-5, return_bool=True) is False


def test_a_lambda_decompose_splits_a_value(width_class, height_class) -> None:
    result = create_object_class(
        "Area", (width_class, height_class), lambda width, height: width * height, decompose=lambda value: (value // 3, 3)
    )

    assert result.decompose_value(15) == (5, 3)
    assert result.meta.is_decomposable is True


def test_a_named_decompose_splits_a_value(width_class, height_class) -> None:
    def decompose(cls, value):
        return value // 3, 3

    result = create_object_class("Area", (width_class, height_class), lambda width, height: width * height, decompose=decompose)

    assert result.decompose_value(15) == (5, 3)


def test_a_named_decompose_without_the_class_works_like_a_lambda(width_class, height_class) -> None:
    def decompose(value):
        return value // 3, 3

    result = create_object_class("Area", (width_class, height_class), lambda width, height: width * height, decompose=decompose)

    assert result.decompose_value(15) == (5, 3)


@pytest.mark.parametrize("decompose", [lambda: (1, 1), lambda a, b: (a, b), 5], ids=["no-parameter", "two-parameters", "number"])
def test_a_decompose_with_no_usable_form_is_refused_by_its_own_card(width_class, height_class, decompose) -> None:
    call = lambda: create_object_class("Area", (width_class, height_class), lambda width, height: width * height, decompose=decompose)

    assert refused(call) == "OBJECT_CREATOR_DECOMPOSE_NOT_VALID_ERROR"


def test_a_validate_with_no_usable_form_is_refused_by_the_card_of_the_constant_layer(width_class, height_class) -> None:
    call = lambda: create_object_class("Area", (width_class, height_class), lambda width, height: width * height, validate=lambda a, b: True)

    assert refused(call) == "CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR"


def test_without_decompose_the_class_cannot_decompose(width_class, height_class) -> None:
    result = create_object_class("Area", (width_class, height_class), lambda width, height: width * height)

    assert result.meta.decompose is UNSET
    assert result.meta.is_decomposable is False


# What is refused.
@pytest.mark.parametrize("name", ["", "  ", 5, None], ids=["empty", "spaces", "number", "none"])
def test_a_name_that_is_not_a_text_is_refused(width_class, name) -> None:
    assert refused(lambda: create_object_class(name, (width_class,), lambda width: width)) == "CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR"


@pytest.mark.parametrize("inners", [None, UNSET], ids=["none", "UNSET"])
def test_missing_inners_are_refused(inners) -> None:
    assert refused(lambda: create_object_class("Area", inners, lambda width: width)) == "OBJECT_CREATOR_COMPOSITE_HAS_INNERS_ERROR"


@pytest.mark.parametrize("logic", [None, UNSET], ids=["none", "UNSET"])
def test_a_missing_logic_is_refused(width_class, logic) -> None:
    assert refused(lambda: create_object_class("Area", (width_class,), logic)) == "OBJECT_CREATOR_COMPOSITE_HAS_LOGIC_ERROR"


def test_inners_that_are_not_a_tuple_are_refused(width_class) -> None:
    assert refused(lambda: create_object_class("Area", [width_class], lambda width: width)) == "OBJECT_CREATOR_INNERS_IS_NOT_TUPLE_ERROR"


def test_an_empty_tuple_of_inners_is_refused(width_class) -> None:
    assert refused(lambda: create_object_class("Area", (), lambda: 1)) == "OBJECT_INNERS_EMPTY_ERROR"


def test_an_inner_that_is_not_a_constant_class_is_refused(width_class) -> None:
    call = lambda: create_object_class("Area", (width_class, 5), lambda width, other: width)

    assert refused(call) == "OBJECT_CREATOR_INNER_IS_NOT_SIMPLE_CONSTANT_SUBCLASS_ERROR"


def test_an_inner_with_a_reserved_name_is_refused() -> None:
    reserved = create_simple_object("Value", default=1, value_type=int)

    assert refused(lambda: create_object_class("Area", (reserved,), lambda value: value)) == "OBJECT_CREATOR_INNER_NAME_RESERVED_ERROR"


def test_the_same_inner_twice_is_refused(width_class) -> None:
    call = lambda: create_object_class("Area", (width_class, width_class), lambda width: width)

    assert refused(call) == "OBJECT_INNERS_NAME_COLLISION_ERROR"


def test_a_rule_that_rejects_the_calculated_default_is_refused(width_class, height_class) -> None:
    call = lambda: create_object_class(
        "Area", (width_class, height_class), lambda width, height: width * height, validate=lambda value: value > 100
    )

    assert refused(call) == "OBJECT_DEFAULT_REJECTED_BY_VALIDATE_ERROR"


# The module of the class.
def test_the_class_belongs_to_the_module_that_made_it(width_class, height_class) -> None:
    result = create_object_class("Area", (width_class, height_class), lambda width, height: width * height)

    assert result.__module__ == __name__


def test_the_module_can_be_named(width_class, height_class) -> None:
    result = create_object_class("Area", (width_class, height_class), lambda width, height: width * height, module="my.package")

    assert result.__module__ == "my.package"
