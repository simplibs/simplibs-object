import pytest

from simplibs.object import BulkCase, create_simple_object, create_simple_object_bulk
from simplibs.object.testing import InnerValue, assert_simple_object


def test_classes_made_in_bulk_are_the_inners_of_a_composite() -> None:
    width, height = create_simple_object_bulk(
        '[{"class_name": "Width", "default": 2}, {"class_name": "Height", "default": 3}]'
    )

    area = create_simple_object("Area", inners=(width, height), logic=lambda width, height: width * height)()
    area.width = 10

    assert area.value == 30


def test_a_composite_can_be_made_in_bulk_from_cases_that_hold_its_parts() -> None:
    width, height = create_simple_object_bulk([BulkCase("Width", default=2), BulkCase("Height", default=3)])

    (area,) = create_simple_object_bulk(
        [BulkCase("Area", inners=(width, height), logic=lambda width, height: width * height, return_instance=True)]
    )

    assert area.value == 6


def test_a_composite_can_be_made_in_bulk_from_a_dict(width_class, height_class) -> None:
    (area_class,) = create_simple_object_bulk(
        [{"class_name": "Area", "inners": (width_class, height_class), "logic": lambda width, height: width * height}]
    )

    assert area_class().value == 6


@pytest.mark.parametrize(
    "source",
    [
        "class_name,default,value_type\nAmount,5,int\nRatio,1.5,float\nLabel,x,str\nActive,true,bool",
        "class_name;default;value_type\nAmount;5;int\nRatio;1.5;float\nLabel;x;str\nActive;true;bool",
        '[{"class_name": "Amount", "default": 5}, {"class_name": "Ratio", "default": 1.5}, '
        '{"class_name": "Label", "default": "x"}, {"class_name": "Active", "default": true}]',
        [["Amount", 5], ["Ratio", 1.5], ["Label", "x"], ["Active", True]],
    ],
    ids=["csv-comma", "csv-semicolon", "json", "table"],
)
def test_every_form_of_input_gives_the_same_four_classes(source) -> None:
    result = create_simple_object_bulk(source)

    assert [(item.__name__, item.meta.value_type, item().value) for item in result] == [
        ("Amount", int, 5),
        ("Ratio", float, 1.5),
        ("Label", str, "x"),
        ("Active", bool, True),
    ]


def test_the_classes_of_a_bulk_pass_the_test_kit_of_the_library(subtests) -> None:
    amount, ratio = create_simple_object_bulk([["Amount", 5], ["Ratio", 1.5]])

    assert_simple_object(subtests, amount, test_value_change=7, test_mutability=8, test_immutability=9)
    assert_simple_object(subtests, ratio, test_value_change=2.5)


def test_a_composite_of_a_bulk_passes_the_test_kit_of_the_library(subtests) -> None:
    width, height = create_simple_object_bulk([["Width", 2], ["Height", 3]])
    area = create_simple_object(
        "Area",
        inners=(width, height),
        logic=lambda width, height: width * height,
        decompose=lambda value: (value // 3, 3),
    )

    assert_simple_object(
        subtests,
        area,
        test_value_change=12,
        test_reactivity_up=InnerValue("width", 10),
        test_reactivity_down=24,
        test_mutability=18,
        test_immutability=9,
    )
