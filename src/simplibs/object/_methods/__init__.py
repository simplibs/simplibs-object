# Inners
from .calculate_value import calculate_value
from .decompose_value import decompose_value


_DESIGN_NOTES = """
# Methods Sub-Package

## Purpose
The functions behind the public classmethods of `SimpleObject`; each is named after its method.

## Internal Components Registry

| Component                         | Type     | Description                                  |
| :-------------------------------- | :------- | :------------------------------------------- |
| `calculate_value`                 | Function | The value from the inners' values.           |
| `decompose_value`                 | Function | The value split into the inners' values.     |
| `_validations`                    | Folder   | The errors of the arguments.                 |
| `_process_calculate_value_params` | Function | Private: the arguments of `calculate_value`. |
"""
