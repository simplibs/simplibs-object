import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.automate_creators.bulk.specific_bulks._helpers import convert_type
from simplibs.sentinels import UNSET


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("int", int), ("str", str), ("float", float), ("bool", bool), ("INT", int), (" Float ", float), ("BoOl", bool)],
)
def test_the_four_names_give_their_types_in_any_case(raw, expected) -> None:
    assert convert_type(raw) is expected


@pytest.mark.parametrize("raw", [None, "", "  "], ids=["none", "empty", "spaces"])
def test_an_empty_cell_has_no_type(raw) -> None:
    assert convert_type(raw) is UNSET


@pytest.mark.parametrize("raw", ["decimal", "list", "integer", "number"])
def test_any_other_name_is_refused(raw) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        convert_type(raw)

    assert caught.value.error_name == "OBJECT_BULK_UNKNOWN_TYPE_NAME_ERROR"
