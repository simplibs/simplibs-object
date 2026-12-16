# Inners
from .create_simple_object_bulk_from_bulk_case_class import create_simple_object_bulk_from_bulk_case_class
from .create_simple_object_bulk_from_csv import create_simple_object_bulk_from_csv
from .create_simple_object_bulk_from_dicts import create_simple_object_bulk_from_dicts
from .create_simple_object_bulk_from_json import create_simple_object_bulk_from_json
from .create_simple_object_bulk_from_table import create_simple_object_bulk_from_table
from .create_simple_object_bulk_from_yaml import create_simple_object_bulk_from_yaml


_DESIGN_NOTES = """
# Sub-Package: automate_creators / bulk / specific_bulks

## Purpose
The runners of bulk creation, one for every form of input.

## Internal Components Registry

| Component                                       | Type     | Description                           |
| :---------------------------------------------- | :------- | :------------------------------------ |
| `create_simple_object_bulk_from_bulk_case_class`| Function | `BulkCase` instances; the engine.     |
| `create_simple_object_bulk_from_csv`            | Function | CSV text with a header.               |
| `create_simple_object_bulk_from_dicts`          | Function | A list or tuple of dictionaries.      |
| `create_simple_object_bulk_from_json`           | Function | A JSON string.                        |
| `create_simple_object_bulk_from_table`          | Function | A list or tuple of rows.              |
| `create_simple_object_bulk_from_yaml`           | Function | A YAML string.                        |
| `_helpers`                                      | Folder   | The converters of the CSV cells.      |
| `_validations`                                  | Folder   | The errors of the runners.            |
"""
