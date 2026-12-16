from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_unknown_type_name

ROWS = [
    pytest.param("decimal", "decimal", id="plain"),
    pytest.param("  Decimal ", "Decimal", id="padded"),
    pytest.param("list", "list", id="another"),
]


@pytest.mark.parametrize(("raw", "shown"), ROWS)
def test_raise_bulk_unknown_type_name_contract(subtests: Any, raw, shown) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_unknown_type_name,
        invalid_params=(raw,),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_UNKNOWN_TYPE_NAME_ERROR",
        label="value_type",
        expected="One of: int, str, float, bool",
        value=raw,
        problem=f"The CSV cell '{shown}' in the column 'value_type' names no supported type.",
        context="Attempted to read the column 'value_type' of a bulk definition in CSV text.",
        how_to_fix=(
            "Write one of the four names: int, str, float or bool (in any case).",
            "Leave the cell empty to let the creator choose the type from the default.",
            "For any other type use the form with Python objects (`BulkCase` or a list of dicts).",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
