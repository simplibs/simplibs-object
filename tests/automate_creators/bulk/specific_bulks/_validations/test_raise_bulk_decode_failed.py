from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_decode_failed

ROWS = [
    pytest.param("[1,", "json", "JSON", ValueError("Expecting value"), id="json"),
    pytest.param("a: [", "yaml", "YAML", KeyError("bad"), id="yaml"),
]


@pytest.mark.parametrize(("raw", "format_name", "upper", "error"), ROWS)
def test_raise_bulk_decode_failed_contract(subtests: Any, raw, format_name, upper, error) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_decode_failed,
        invalid_params=(raw, format_name, error),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_DECODE_FAILED_ERROR",
        label="bulk content",
        expected=f"A valid, syntax-correct {upper} formatted string",
        value=raw,
        problem=(
            f"Failed to parse provided {upper} string into structured data. "
            f"Underlying decoder error: {error}"
        ),
        context=f"Attempted to deserialize bulk object definitions from {upper} text stream.",
        how_to_fix=(
            f"Verify that the input string is valid {upper} syntax.",
            "Check for common syntax errors like missing quotes, trailing commas, or invalid indentation.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
