import csv
from typing import Any
# Outers
from ..BulkCase import BulkCase
# Inners
from .create_simple_object_bulk_from_bulk_case_class import (
    create_simple_object_bulk_from_bulk_case_class,
)
from ._helpers import convert_bool, convert_callable, convert_type, convert_value
from ._validations import raise_bulk_input_not_str


def create_simple_object_bulk_from_csv(
    csv_string: str,
) -> list[Any]:
    """Create many classes or instances from a CSV string with a header.

    Args:
        csv_string: CSV text; the header names the arguments of `BulkCase` (`class_name`, `default`, ...).

    Returns:
        The created classes or instances.

    Raises:
        SimpleRuntimeError: If the input is not a string, or a callable column is not empty.
    """

    # 1. A string
    if not isinstance(csv_string, str):
        raise_bulk_input_not_str(csv_string, "csv")

    # 2. The rows under the header; the delimiter is the one the header uses
    lines = csv_string.strip().splitlines()
    header = lines[0] if lines else ""
    delimiter = ";" if ";" in header and "," not in header else ","
    reader = csv.DictReader(lines, delimiter=delimiter)
    # 2.1 The names of the columns are read without the spaces around them (`class_name, default`)
    if reader.fieldnames:
        reader.fieldnames = [name.strip() for name in reader.fieldnames]
    bulk = []

    # 3. One BulkCase per row
    for row in reader:
        # 3.1 The type of the row first: it decides how the default is read
        value_type = convert_type(row.get("value_type"))

        # 3.2 The cells
        converted = {
            "class_name": row.get("class_name"),
            "default": convert_value(row.get("default"), value_type),
            "value_type": value_type,
            "validate": convert_callable(row.get("validate"), "validate"),
            "logic": convert_callable(row.get("logic"), "logic"),
            "decompose": convert_callable(row.get("decompose"), "decompose"),
            "return_instance": convert_bool(row.get("return_instance"), default=BulkCase.return_instance),
            "as_atom": convert_bool(row.get("as_atom"), default=BulkCase.as_atom),
            "mutable": convert_bool(row.get("mutable"), default=BulkCase.mutable),
        }
        # 3.3 The case
        bulk.append(BulkCase(**converted))

    # 4. Create them
    return create_simple_object_bulk_from_bulk_case_class(tuple(bulk))


_DESIGN_NOTES = """
# create_simple_object_bulk_from_csv — Bulk Creation From CSV

## Purpose
The runner for CSV text with a header. The cells are text, so each column goes through a converter of its own.

## Notes
- The names in the header are read without the spaces around them, so `class_name, default` works as `class_name,default`.
- A CSV file cannot carry a callable, so the columns `validate`, `logic` and `decompose` have to be empty.
- A switch column that is missing or empty keeps the default of `BulkCase`, so `mutable` is `True` unless the cell says otherwise.
- The delimiter is `;` when the header has `;` and no `,`, else `,`; the router in `create_simple_object_bulk`
  accepts both.
"""
