import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.object import create_simple_object
from simplibs.object.automate_creators._helpers import load_parameters_from_inners


def test_it_gives_the_default_of_every_inner_by_its_name(width_class, height_class) -> None:
    assert load_parameters_from_inners("Area", (width_class, height_class)) == {"width": 2, "height": 3}


def test_the_order_is_the_order_of_the_inners(width_class, height_class) -> None:
    assert list(load_parameters_from_inners("Area", (height_class, width_class))) == ["height", "width"]


def test_a_composite_inner_gives_its_calculated_default(area_class, depth_class) -> None:
    assert load_parameters_from_inners("Volume", (area_class, depth_class)) == {"area": 6, "depth": 2}


def test_no_inner_gives_no_parameter() -> None:
    assert load_parameters_from_inners("Area", ()) == {}


@pytest.mark.parametrize("inners", [[1], None, "ab", {1}, 5], ids=["list", "none", "text", "set", "number"])
def test_inners_that_are_not_a_tuple_are_refused(inners) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        load_parameters_from_inners("Area", inners)

    assert caught.value.error_name == "OBJECT_CREATOR_INNERS_IS_NOT_TUPLE_ERROR"


@pytest.mark.parametrize("inner", [5, "Width", None, int, len], ids=["number", "text", "none", "int", "function"])
def test_an_inner_that_is_not_a_constant_class_is_refused(width_class, inner) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        load_parameters_from_inners("Area", (width_class, inner))

    assert caught.value.error_name == "OBJECT_CREATOR_INNER_IS_NOT_SIMPLE_CONSTANT_SUBCLASS_ERROR"


def test_an_instance_of_an_inner_is_refused(width_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        load_parameters_from_inners("Area", (width_class(),))

    assert caught.value.error_name == "OBJECT_CREATOR_INNER_IS_NOT_SIMPLE_CONSTANT_SUBCLASS_ERROR"


@pytest.mark.parametrize("name", ["Value", "Meta", "From", "Owner"])
def test_an_inner_with_a_reserved_name_is_refused(name) -> None:
    reserved = create_simple_object(name, default=1, value_type=int)

    with pytest.raises(SimpleDefinitionError) as caught:
        load_parameters_from_inners("Area", (reserved,))

    assert caught.value.error_name == "OBJECT_CREATOR_INNER_NAME_RESERVED_ERROR"
