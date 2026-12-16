# Inners
from .raise_bulk_item_is_not_bulk_dict import raise_bulk_item_is_not_bulk_dict
from .raise_bulk_item_is_not_dict import raise_bulk_item_is_not_dict
from .raise_bulk_dict_not_valid import raise_bulk_dict_not_valid
from .raise_bulk_csv_callable_not_supported import raise_bulk_csv_callable_not_supported
from .raise_bulk_data_not_list import raise_bulk_data_not_list
from .raise_bulk_decode_failed import raise_bulk_decode_failed
from .raise_bulk_input_not_sequence import raise_bulk_input_not_sequence
from .raise_bulk_input_not_str import raise_bulk_input_not_str
from .raise_bulk_table_row_not_sequence import raise_bulk_table_row_not_sequence
from .raise_bulk_unknown_type_name import raise_bulk_unknown_type_name
from .raise_bulk_yaml_import_failed import raise_bulk_yaml_import_failed


_DESIGN_NOTES = """
# Sub-Package: automate_creators / bulk / specific_bulks / _validations

## Purpose
The errors of the runners of bulk creation.

## Internal Components Registry

| Component                               | Type     | Description                                                                                  |
| :-------------------------------------- | :------- | :------------------------------------------------------------------------------------------- |
| `raise_bulk_item_is_not_bulk_dict`      | Function | Validates that a provided bulk element is an instance of BulkCase.                           |
| `raise_bulk_item_is_not_dict`           | Function | Raises SimpleRuntimeError when an item of a list of dictionaries is not a dictionary.        |
| `raise_bulk_dict_not_valid`             | Function | Raises SimpleRuntimeError for a dictionary with unknown keys or without `class_name`.        |
| `raise_bulk_csv_callable_not_supported` | Function | Raises SimpleRuntimeError when executable parameters are specified in CSV input.             |
| `raise_bulk_data_not_list`              | Function | Raises SimpleRuntimeError when deserialized bulk data (JSON/YAML) is not a list.             |
| `raise_bulk_decode_failed`              | Function | Raises SimpleRuntimeError when JSON or YAML deserialization fails.                           |
| `raise_bulk_input_not_sequence`         | Function | Raises SimpleRuntimeError when bulk input for dicts or table runners is not a list or tuple. |
| `raise_bulk_input_not_str`              | Function | Raises SimpleRuntimeError when bulk text input (CSV/JSON/YAML) is not a string.              |
| `raise_bulk_table_row_not_sequence`     | Function | Raises SimpleRuntimeError when a specific row in 2D matrix input is not a sequence.          |
| `raise_bulk_unknown_type_name`          | Function | Raises SimpleRuntimeError when a `value_type` cell of a CSV names no supported type.         |
| `raise_bulk_yaml_import_failed`         | Function | Raises SimpleRuntimeError when PyYAML package is missing during YAML parsing.                |
"""
