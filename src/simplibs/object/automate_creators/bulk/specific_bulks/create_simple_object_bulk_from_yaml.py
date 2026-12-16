from typing import Any
# Inners
from .create_simple_object_bulk_from_dicts import create_simple_object_bulk_from_dicts
from ._validations import (
    raise_bulk_data_not_list,
    raise_bulk_decode_failed,
    raise_bulk_input_not_str,
    raise_bulk_yaml_import_failed,
)


def create_simple_object_bulk_from_yaml(
    yaml_string: str,
) -> list[Any]:
    """Create many classes or instances from a YAML string.

    Args:
        yaml_string: A YAML list of mappings; the keys are the arguments of `BulkCase`.

    Returns:
        The created classes or instances.

    Raises:
        SimpleRuntimeError: If the input is not a string, PyYAML is missing, the text is not valid YAML,
            or its root is not a list.
    """

    # 1. A string
    if not isinstance(yaml_string, str):
        raise_bulk_input_not_str(yaml_string, "yaml")

    # 2. PyYAML is imported only here, because it is not a dependency of the library
    try:
        import yaml
    except ImportError:
        raise_bulk_yaml_import_failed()

    # 3. Parse it
    try:
        data = yaml.safe_load(yaml_string)
    except Exception as exc:
        raise_bulk_decode_failed(yaml_string, "yaml", exc)

    # 4. The root is a list
    if not isinstance(data, list):
        raise_bulk_data_not_list(data, "yaml")

    # 5. Create them
    return create_simple_object_bulk_from_dicts(data)


_DESIGN_NOTES = """
# create_simple_object_bulk_from_yaml — Bulk Creation From YAML

## Purpose
The runner for a YAML string. It parses the text and hands the list of mappings to the runner for dictionaries.

## Local Import
PyYAML is not a dependency of the library, so it is imported inside the function; a missing package ends in
`raise_bulk_yaml_import_failed` and does not stop the import of the module.
"""
