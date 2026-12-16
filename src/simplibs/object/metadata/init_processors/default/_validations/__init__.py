# Inners
from .raise_default_is_defined_in_composition import raise_default_is_defined_in_composition


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The error about `_default` of a composite.

## Internal Components Registry

| Component                                 | Type     | Description                     |
| :---------------------------------------- | :------- | :------------------------------ |
| `raise_default_is_defined_in_composition` | Function | A composite defines `_default`. |
"""
