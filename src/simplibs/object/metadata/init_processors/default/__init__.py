# Inners
from ._validations import raise_default_is_defined_in_composition


_DESIGN_NOTES = """
# Default Sub-Package

## Purpose
The check of `_default` for a composite.

## Internal Components Registry

| Component                                 | Type     | Description                     |
| :---------------------------------------- | :------- | :------------------------------ |
| `raise_default_is_defined_in_composition` | Function | A composite defines `_default`. |
| `_validations`                            | Folder   | The error.                      |
"""
