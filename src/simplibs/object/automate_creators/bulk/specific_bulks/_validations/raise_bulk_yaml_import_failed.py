from typing import NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_yaml_import_failed() -> NoReturn:
    """Raise the error for a YAML string when PyYAML is not installed.
    """

    # 1. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_YAML_IMPORT_FAILED_ERROR",
        label="pyyaml",
        expected="Installed 'pyyaml' package in the python environment",
        value="ModuleNotFoundError: yaml",
        problem=(
            "Cannot execute bulk creation from YAML because the 'PyYAML' library is not installed."
        ),
        context="Attempted to invoke 'create_simple_object_bulk_from_yaml'.",
        how_to_fix=(
            "Install the PyYAML library using pip: 'pip install pyyaml'.",
            "Alternatively, use JSON, CSV, or python dictionary runners which do not require external dependencies.",
        ),
        exception=ImportError,
    )


_DESIGN_NOTES = """
# raise_bulk_yaml_import_failed — A yaml string when pyyaml is not installed

## Purpose
PyYAML is not a dependency of the library. The runner for YAML calls this function when the import fails.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ImportError`, so a plain `except ImportError` catches it as well.
`error_name` is `OBJECT_BULK_YAML_IMPORT_FAILED_ERROR`.
"""
