# Inners
from .raise_inners_not_defined import raise_inners_not_defined
from .validate_inner_is_class import validate_inner_is_class
from .validate_inner_is_not_simple_class import validate_inner_is_not_simple_class
from .validate_inner_is_simple_subclass import validate_inner_is_simple_subclass
from .validate_inners_is_not_empty import validate_inners_is_not_empty
from .validate_inners_is_tuple import validate_inners_is_tuple
from .validate_inner_name_not_claimed import validate_inner_name_not_claimed
from .validate_inner_name_not_reserved import validate_inner_name_not_reserved


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of `_inners`.

## Internal Components Registry

| Component                            | Type     | Description                             |
| :----------------------------------- | :------- | :-------------------------------------- |
| `validate_inner_is_class`            | Function | An inner is a class.                    |
| `validate_inner_is_not_simple_class` | Function | An inner is a concrete class.           |
| `validate_inner_is_simple_subclass`  | Function | An inner derives from `SimpleConstant`. |
| `raise_inners_not_defined`           | Function | `_inners` is not defined.               |
| `validate_inners_is_not_empty`       | Function | `_inners` is not empty.                 |
| `validate_inners_is_tuple`           | Function | `_inners` is a tuple.                   |
| `validate_inner_name_not_claimed`    | Function | No sibling creates the same attribute.  |
| `validate_inner_name_not_reserved`   | Function | No inner creates a reserved attribute.  |
| `_exception_info_for_inners`         | Function | Private: the facts the errors share.    |
"""
