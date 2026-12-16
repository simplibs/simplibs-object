# Inners
from .validate_method_is_defined import validate_method_is_defined


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of the methods of a composite that the constant layer does not need.

## Internal Components Registry

| Component                    | Type     | Description                                    |
| :--------------------------- | :------- | :--------------------------------------------- |
| `validate_method_is_defined` | Function | The class itself defines the method.           |
"""
