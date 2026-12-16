from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_data_not_list

ROWS = [
    pytest.param({"class_name": "A"}, "json", "JSON", "dict", id="dict-in-json"),
    pytest.param("text", "yaml", "YAML", "str", id="text-in-yaml"),
    pytest.param(5, "json", "JSON", "int", id="number-in-json"),
    pytest.param(None, "yaml", "YAML", "NoneType", id="none-in-yaml"),
]


@pytest.mark.parametrize(("data", "format_name", "upper", "type_name"), ROWS)
def test_raise_bulk_data_not_list_contract(subtests: Any, data, format_name, upper, type_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_data_not_list,
        invalid_params=(data, format_name),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_DATA_NOT_LIST_ERROR",
        label="bulk data",
        expected=f"A list/array of dictionary objects in {upper} root",
        value=type_name,
        problem=(
            f"Parsed {upper} payload root must be a list of definition objects, "
            f"received type '{type_name}' instead."
        ),
        context=f"Attempted bulk creation from parsed {upper} data.",
        how_to_fix=(
            f"Ensure the top-level structure in your {upper} is a list/array (e.g. '[{{...}}, {{...}}]').",
            "Single objects or key-value maps at root level are not supported for bulk generation.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
