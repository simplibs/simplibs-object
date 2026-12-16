# Inners
from .convert_bool import convert_bool
from .convert_callable import convert_callable
from .convert_type import convert_type
from .convert_value import convert_value
from .get_row_item import get_row_item


_DESIGN_NOTES = """
# Helpers Sub-Package

## Purpose
The small steps of the CSV and table runners.

## Internal Components Registry

| Component          | Type     | Description                                         |
| :----------------- | :------- | :-------------------------------------------------- |
| `convert_bool`     | Function | A cell of a switch column.                          |
| `convert_callable` | Function | A cell of a callable column: only empty is allowed. |
| `convert_type`     | Function | A cell of the `value_type` column.                  |
| `convert_value`    | Function | A cell of the `default` column.                     |
| `get_row_item`     | Function | An item of a table row, or a default.               |
"""
