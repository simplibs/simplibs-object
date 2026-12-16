from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_item_is_not_dict

ROWS = [
    pytest.param(1, 0, "int", id="number-first"),
    pytest.param("text", 3, "str", id="text-fourth"),
    pytest.param(None, 12, "NoneType", id="none-thirteenth"),
    pytest.param(["class_name", "A"], 1, "list", id="list-second"),
]


@pytest.mark.parametrize(("item", "index", "type_name"), ROWS)
def test_raise_bulk_item_is_not_dict_contract(subtests: Any, item, index, type_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_item_is_not_dict,
        invalid_params=(item, index),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_ITEM_IS_NOT_DICT_ERROR",
        label="bulk item",
        expected="A dictionary whose keys are the arguments of BulkCase",
        value=type_name,
        problem=f"Element at index {index} of the list is not a dictionary (received type '{type_name}').",
        context="Attempted to perform bulk object generation using 'create_simple_object_bulk_from_dicts'.",
        how_to_fix=(
            "Make every item of the list a dictionary, e.g. {'class_name': 'MyConst', 'default': 10}.",
            "In JSON and YAML the root has to be a list of objects (mappings), not of numbers or text.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
