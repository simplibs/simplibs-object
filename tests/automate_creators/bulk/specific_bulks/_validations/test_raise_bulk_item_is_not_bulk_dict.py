from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_item_is_not_bulk_dict

ROWS = [
    pytest.param({"class_name": "A"}, 0, "dict", id="dict-first"),
    pytest.param("text", 3, "str", id="text-fourth"),
    pytest.param(None, 12, "NoneType", id="none-thirteenth"),
]


@pytest.mark.parametrize(("item", "index", "type_name"), ROWS)
def test_raise_bulk_item_is_not_bulk_dict_contract(subtests: Any, item, index, type_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_item_is_not_bulk_dict,
        invalid_params=(item, index),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_ITEM_IS_NOT_BULK_DICT_ERROR",
        label="bulk item",
        expected="An instance of BulkCase",
        value=type_name,
        problem=(
            f"Element at index {index} in the bulk creation sequence is not a 'BulkCase' instance "
            f"(received type '{type_name}')."
        ),
        context="Attempted to perform bulk object generation using 'create_simple_object_bulk_from_bulk_case_class'.",
        how_to_fix=(
            "Ensure all items passed to bulk creation are wrapped in 'BulkCase' specification instances.",
            "Example: create_simple_object_bulk_from_bulk_case_class([BulkCase(class_name='MyConst', default=10), ...])",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
