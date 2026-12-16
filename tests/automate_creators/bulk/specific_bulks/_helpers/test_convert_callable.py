import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.automate_creators.bulk.specific_bulks._helpers import convert_callable
from simplibs.sentinels import UNSET


@pytest.mark.parametrize("raw", [None, "", " ", "   \t "], ids=["none", "empty", "space", "spaces-and-tab"])
def test_an_empty_cell_has_no_callable(raw) -> None:
    assert convert_callable(raw, "logic") is UNSET


@pytest.mark.parametrize("param_name", ["validate", "logic", "decompose"])
def test_a_cell_with_text_is_refused_and_the_card_names_the_column(param_name) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        convert_callable("lambda value: value", param_name)

    assert caught.value.error_name == "OBJECT_BULK_CSV_CALLABLE_NOT_SUPPORTED_ERROR"
    assert caught.value.label == param_name
