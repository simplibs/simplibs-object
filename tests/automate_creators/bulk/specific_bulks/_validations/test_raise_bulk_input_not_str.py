from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_input_not_str

ROWS = [
    pytest.param(5, "int", "json", "JSON", id="number-for-json"),
    pytest.param(None, "NoneType", "csv", "CSV", id="none-for-csv"),
    pytest.param(b"a", "bytes", "yaml", "YAML", id="bytes-for-yaml"),
]


@pytest.mark.parametrize(("value", "type_name", "format_name", "upper"), ROWS)
def test_raise_bulk_input_not_str_contract(subtests: Any, value, type_name, format_name, upper) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_input_not_str,
        invalid_params=(value, format_name),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_INPUT_NOT_STR_ERROR",
        label="bulk input",
        expected=f"A raw {upper} content string",
        value=type_name,
        problem=(
            f"Bulk creation input for {upper} must be a string, "
            f"received type '{type_name}' instead."
        ),
        context=f"Attempted to parse bulk definitions using 'create_simple_object_bulk_from_{format_name}'.",
        how_to_fix=(
            f"Ensure the input provided to 'create_simple_object_bulk_from_{format_name}' is a valid string.",
            "If reading from a file, make sure to read its text content first (e.g., path.read_text()).",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


def test_the_name_of_the_format_is_written_in_lower_case_in_the_name_of_the_runner() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        raise_bulk_input_not_str(5, "JSON")

    assert "create_simple_object_bulk_from_json" in caught.value.context
    assert "JSON" in caught.value.problem
