from typing import Any

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_yaml_import_failed


def test_raise_bulk_yaml_import_failed_contract(subtests: Any) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_yaml_import_failed,
        invalid_params=(),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_YAML_IMPORT_FAILED_ERROR",
        label="pyyaml",
        expected="Installed 'pyyaml' package in the python environment",
        value="ModuleNotFoundError: yaml",
        problem="Cannot execute bulk creation from YAML because the 'PyYAML' library is not installed.",
        context="Attempted to invoke 'create_simple_object_bulk_from_yaml'.",
        how_to_fix=(
            "Install the PyYAML library using pip: 'pip install pyyaml'.",
            "Alternatively, use JSON, CSV, or python dictionary runners which do not require external dependencies.",
        ),
        exception=ImportError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, ImportError)
