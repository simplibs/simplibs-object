import sys
import pytest

from simplibs.base.exceptions import SimpleDefinitionError, SimpleRuntimeError
from simplibs.object.automate_creators.bulk.specific_bulks import create_simple_object_bulk_from_csv


def refused(call) -> str:
    with pytest.raises((SimpleRuntimeError, SimpleDefinitionError)) as caught:
        call()
    return caught.value.error_name


def test_every_row_gives_its_class_in_order() -> None:
    result = create_simple_object_bulk_from_csv("class_name,default\nWidth,2\nName,x")

    assert [item.__name__ for item in result] == ["Width", "Name"]
    assert [item().value for item in result] == [2, "x"]


def test_the_semicolon_is_the_delimiter_when_the_header_has_no_comma() -> None:
    result = create_simple_object_bulk_from_csv("class_name;default\nWidth;2\nName;x")

    assert [item().value for item in result] == [2, "x"]


def test_the_comma_wins_when_the_header_has_both() -> None:
    result = create_simple_object_bulk_from_csv("class_name,default,note;x\nWidth,2,a;b")

    assert result[0]().value == 2


def test_the_column_of_the_type_decides_how_the_default_is_read() -> None:
    result = create_simple_object_bulk_from_csv(
        "class_name,default,value_type\nA,12,str\nB,12,int\nC,12,float\nD,true,bool\nE,no,bool"
    )

    assert [(item.meta.value_type, item().value) for item in result] == [
        (str, "12"),
        (int, 12),
        (float, 12.0),
        (bool, True),
        (bool, False),
    ]


def test_without_a_type_the_default_is_read_as_a_number_when_it_can() -> None:
    result = create_simple_object_bulk_from_csv("class_name,default\nA,12\nB,2.5\nC,text")

    assert [item().value for item in result] == [12, 2.5, "text"]


def test_the_cells_are_stripped() -> None:
    (result,) = create_simple_object_bulk_from_csv("class_name,default,value_type\nWidth, 12 , INT ")

    assert result.meta.value_type is int
    assert result().value == 12


def test_the_text_may_start_and_end_with_empty_lines() -> None:
    result = create_simple_object_bulk_from_csv("\n\nclass_name,default\nWidth,2\n\n")

    assert [item.__name__ for item in result] == ["Width"]


def test_the_instance_flag_gives_an_instance() -> None:
    first, second = create_simple_object_bulk_from_csv(
        "class_name,default,return_instance\nWidth,2,true\nHeight,3,false"
    )

    assert first.value == 2
    assert isinstance(second, type)


@pytest.mark.parametrize(("cell", "can_change"), [("true", True), ("yes", True), ("1", True), ("false", False), ("no", False)])
def test_the_mutable_column_decides_whether_an_instance_can_change(cell, can_change) -> None:
    (instance,) = create_simple_object_bulk_from_csv(f"class_name,default,return_instance,mutable\nWidth,2,true,{cell}")

    if can_change:
        instance.value = 5
        assert instance.value == 5
    else:
        with pytest.raises(AttributeError):
            instance.value = 5


@pytest.mark.parametrize(
    "text",
    [
        "class_name,default,return_instance\nWidth,2,true",
        "class_name,default,return_instance,mutable\nWidth,2,true,",
        "class_name,default,return_instance,mutable\nWidth,2,true,  ",
    ],
    ids=["no-column", "empty-cell", "blank-cell"],
)
def test_a_missing_or_empty_mutable_leaves_the_instance_mutable_like_a_bulk_case(text) -> None:
    (instance,) = create_simple_object_bulk_from_csv(text)

    instance.value = 5

    assert instance.value == 5


def test_a_missing_return_instance_and_as_atom_stay_off() -> None:
    (result,) = create_simple_object_bulk_from_csv("class_name,default\nWidth,2")

    assert isinstance(result, type)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("class_name,default\nWidth,2", (False, False, True)),
        ("class_name,default,return_instance,as_atom,mutable\nWidth,2,,,", (False, False, True)),
        ("class_name,default,return_instance,as_atom,mutable\nWidth,2,true,true,false", (True, True, False)),
        ("class_name,default,return_instance,as_atom,mutable\nWidth,2,no,no,yes", (False, False, True)),
    ],
    ids=["no-columns", "empty-cells", "all-switched", "words"],
)
def test_the_switches_of_the_case_are_the_cells_or_the_defaults_of_the_bulk_case(monkeypatch, text, expected) -> None:
    cases = []
    module = sys.modules[create_simple_object_bulk_from_csv.__module__]
    monkeypatch.setattr(module, "create_simple_object_bulk_from_bulk_case_class", lambda bulk: cases.extend(bulk) or [])

    create_simple_object_bulk_from_csv(text)

    (case,) = cases
    assert (case.return_instance, case.as_atom, case.mutable) == expected


def test_only_the_header_gives_nothing() -> None:
    assert create_simple_object_bulk_from_csv("class_name,default") == []


@pytest.mark.parametrize("column", ["validate", "logic", "decompose"])
def test_a_callable_in_a_cell_is_refused(column) -> None:
    text = f"class_name,default,{column}\nWidth,2,lambda value: value"

    assert refused(lambda: create_simple_object_bulk_from_csv(text)) == "OBJECT_BULK_CSV_CALLABLE_NOT_SUPPORTED_ERROR"


def test_an_empty_callable_cell_is_fine() -> None:
    (result,) = create_simple_object_bulk_from_csv("class_name,default,logic,validate,decompose\nWidth,2,,,")

    assert result().value == 2


def test_an_unknown_type_name_is_refused() -> None:
    assert refused(lambda: create_simple_object_bulk_from_csv("class_name,default,value_type\nWidth,2,decimal")) == (
        "OBJECT_BULK_UNKNOWN_TYPE_NAME_ERROR"
    )


def test_a_row_without_a_default_is_refused() -> None:
    assert refused(lambda: create_simple_object_bulk_from_csv("class_name,default\nWidth,")) == "CONSTANT_CREATOR_DEFAULT_MISSING_ERROR"


def test_a_row_without_a_name_is_refused() -> None:
    assert refused(lambda: create_simple_object_bulk_from_csv("class_name,default\n,2")) == "CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR"


def test_a_default_that_does_not_fit_the_type_is_refused_by_the_creator() -> None:
    text = "class_name,default,value_type\nWidth,abc,int"

    assert refused(lambda: create_simple_object_bulk_from_csv(text)).startswith("CONSTANT_")


@pytest.mark.parametrize("bad", [5, None, b"a,b", ["a"]], ids=["number", "none", "bytes", "list"])
def test_an_input_that_is_not_a_string_is_refused(bad) -> None:
    assert refused(lambda: create_simple_object_bulk_from_csv(bad)) == "OBJECT_BULK_INPUT_NOT_STR_ERROR"


def test_the_names_in_the_header_are_read_without_the_spaces_around_them() -> None:
    classes = create_simple_object_bulk_from_csv("class_name , default\nWidth,2\nHeight,3")

    assert [cls().value for cls in classes] == [2, 3]


def test_an_empty_text_has_no_header_and_gives_nothing() -> None:
    assert create_simple_object_bulk_from_csv("") == []
