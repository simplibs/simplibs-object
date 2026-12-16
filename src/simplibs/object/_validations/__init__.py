# Inners
from .raise_class_not_decomposeable import raise_class_not_decomposeable
from .validate_composite_default_is_accepted_by_rule import validate_composite_default_is_accepted_by_rule
from .validate_decompose_result import validate_decompose_result


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The errors that `_methods`, the property builders and the metadata share.

## Internal Components Registry

| Component                       | Type     | Description                                               |
| :------------------------------ | :------- | :-------------------------------------------------------- |
| `raise_class_not_decomposeable` | Function | A value assigned to a composite that cannot decompose it. |
| `validate_composite_default_is_accepted_by_rule` | Function | The rule `_validate` accepts the calculated default.      |
| `validate_decompose_result`     | Function | `_decompose` returned a tuple with one item per inner.    |

## Layering & Design
It lives in the root because its users are in `_methods/` and `property_builders/`.
"""
