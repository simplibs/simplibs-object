# Inners
from .raise_calculate_default_failed import raise_calculate_default_failed
from .raise_creator_decompose_not_valid import raise_creator_decompose_not_valid
from .raise_creator_logic_not_valid import raise_creator_logic_not_valid
from .raise_inners_is_not_tuple import raise_inners_is_not_tuple
from .raise_inner_is_not_simple_constant_subclass import raise_inner_is_not_simple_constant_subclass
from .raise_inner_name_is_reserved import raise_inner_name_is_reserved


_DESIGN_NOTES = """
# Sub-Package: automate_creators / _helpers / _validations

## Purpose
The errors of the helpers of the creators.

## Internal Components Registry

| Component                                     | Type     | Description                                                                             |
| :-------------------------------------------- | :------- | :-------------------------------------------------------------------------------------- |
| `raise_calculate_default_failed`              | Function | Raises a structured error when logic invocation fails during default value calculation. |
| `raise_creator_decompose_not_valid`           | Function | `decompose` is neither a short callable nor a function `(cls, value)`.                  |
| `raise_creator_logic_not_valid`               | Function | `logic` is neither a short callable nor a function `(cls, ...)`.                        |
| `raise_inners_is_not_tuple`                   | Function | The inners are not a tuple.                                                             |
| `raise_inner_is_not_simple_constant_subclass` | Function | An inner is not a subclass of `SimpleConstant`.                                         |
| `raise_inner_name_is_reserved`                | Function | An inner name is reserved by the framework or is a keyword.                             |
"""
