# Inners
from .process_inners import process_inners
from .compute_names_unique import compute_names_unique
from .verify_siblings_names import verify_siblings_names


_DESIGN_NOTES = """
# Inners Sub-Package

## Purpose
The processing of `_inners`.

## Internal Components Registry

| Component              | Type     | Description                               |
| :--------------------- | :------- | :---------------------------------------- |
| `process_inners`       | Function | The checked `_inners`.                    |
| `compute_names_unique` | Function | Whether the names in the tree are unique. |
| `verify_siblings_names`| Function | The names of the direct inners.           |
| `_validations`         | Folder   | The checks.                               |
"""
