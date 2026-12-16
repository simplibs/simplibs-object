# Inners
from .raise_duplicate_argument_error import raise_duplicate_argument_error
from .raise_too_many_positional_args_error import raise_too_many_positional_args_error
from .raise_unknown_parameter_error import raise_unknown_parameter_error


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The errors of `calculate_value`.

## Internal Components Registry

| Component                              | Type     | Description                            |
| :------------------------------------- | :------- | :------------------------------------- |
| `raise_duplicate_argument_error`       | Function | A parameter given twice.               |
| `raise_too_many_positional_args_error` | Function | More positional arguments than inners. |
| `raise_unknown_parameter_error`        | Function | A keyword that matches no inner.       |
"""
