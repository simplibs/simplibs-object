from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk._validations import raise_bulk_unrecognized_item

ROWS = [
    pytest.param(5, "int", id="number"),
    pytest.param("text", "str", id="text"),
    pytest.param(None, "NoneType", id="none"),
    pytest.param(1.5, "float", id="float"),
    pytest.param({1}, "set", id="set"),
]


@pytest.mark.parametrize(("first_item", "type_name"), ROWS)
def test_raise_bulk_unrecognized_item_contract(subtests: Any, first_item, type_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_unrecognized_item,
        invalid_params=(first_item,),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_UNRECOGNIZED_ITEM_ERROR",
        label="bulk item",
        expected="A sequence of BulkCase instances, dicts or table rows (lists or tuples)",
        value=type_name,
        problem=(
            f"The first item of the bulk sequence has the type '{type_name}', "
            "which 'create_simple_object_bulk' cannot recognize."
        ),
        context="Attempted bulk creation using 'create_simple_object_bulk'.",
        how_to_fix=(
            "Pass a list or tuple of BulkCase instances, of dicts or of table rows.",
            "Example: create_simple_object_bulk([{'class_name': 'MyConstant', 'default': 100}])",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
