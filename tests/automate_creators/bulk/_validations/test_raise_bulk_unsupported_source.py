from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk._validations import raise_bulk_unsupported_source

ROWS = [
    pytest.param(5, "int", id="number"),
    pytest.param(None, "NoneType", id="none"),
    pytest.param({"a": 1}, "dict", id="dict"),
    pytest.param(b"text", "bytes", id="bytes"),
]


@pytest.mark.parametrize(("source", "type_name"), ROWS)
def test_raise_bulk_unsupported_source_contract(subtests: Any, source, type_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_unsupported_source,
        invalid_params=(source,),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_UNSUPPORTED_SOURCE_ERROR",
        label="bulk source",
        expected="A list or tuple, or a string with JSON, YAML or CSV",
        value=type_name,
        problem=(
            f"The input of 'create_simple_object_bulk' has the type '{type_name}', "
            "which is not supported."
        ),
        context="Attempted bulk creation using 'create_simple_object_bulk'.",
        how_to_fix=(
            "Pass a list or tuple of BulkCase instances, of dicts or of table rows, "
            "or a string with JSON, YAML or CSV.",
            "Example: create_simple_object_bulk('[{\"class_name\": \"MyConstant\", \"default\": 100}]')",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
