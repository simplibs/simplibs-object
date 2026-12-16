from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_csv_callable_not_supported


@pytest.mark.parametrize("param_name", ["validate", "logic", "decompose"])
def test_raise_bulk_csv_callable_not_supported_contract(subtests: Any, param_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_csv_callable_not_supported,
        invalid_params=(param_name,),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_CSV_CALLABLE_NOT_SUPPORTED_ERROR",
        label=param_name,
        expected=f"Empty field or omit column '{param_name}' in CSV file",
        value=param_name,
        problem=(
            "CSV bulk creation does not support executable Python callables or functions "
            f"for parameter '{param_name}'."
        ),
        context="Attempted to parse callable logic or validation handlers from a flat CSV text stream.",
        how_to_fix=(
            f"Remove value from '{param_name}' column when creating objects from CSV.",
            "If your dynamic objects require 'logic', 'validate', or 'decompose' callables, "
            "use JSON, YAML, or direct Python dicts / BulkCase objects instead.",
        ),
        exception=ValueError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ValueError)
