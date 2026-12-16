# Inners
from .verify_classmethod_for_object import verify_classmethod_for_object
from .decompose_method import verify_decompose_outcome


_DESIGN_NOTES = """
# Methods Sub-Package

## Purpose
The verification of the methods of a composite.

## Internal Components Registry

| Component                       | Type     | Description                         |
| :------------------------------ | :------- | :---------------------------------- |
| `verify_classmethod_for_object` | Function | Checks or inherits a method.        |
| `verify_decompose_outcome`      | Function | Checks the dry run of `_decompose`. |
| `decompose_method`              | Folder   | The check of `_decompose`.          |
| `_clone_classmethod`            | Function | Private: a copy of a classmethod.   |
| `_install_classmethod_clone`    | Function | Private: sets the copy on the class.|
| `_validations`                  | Folder   | The check that a method is defined. |
| `_find_core_class`              | Function | Private: the nearest core class.    |
"""
