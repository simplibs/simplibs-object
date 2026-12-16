from simplibs.constant.testing import TestMixin
# Inners
from .InnerValue import InnerValue
from .ObjectCase import ObjectCase


_DESIGN_NOTES = """
# Sub-Package: testing / containers

## Purpose
The containers that describe a test: the path of a nested value and the case of a class.

## Internal Components Registry

| Component      | Type      | Description                                                                                     |
| :------------- | :-------- | :---------------------------------------------------------------------------------------------- |
| `TestMixin`    | Re-export | Re-exported from `simplibs-constant`.                                                           |
| `InnerValue`   | Class     | Represents a target property path update and value payload for nested composite testing.        |
| `ObjectCase`   | Class     | Declarative reusable container configuration for testing SimpleObject / SimpleConstant classes. |
| `_validations` | Folder    | The errors of `InnerValue`.                                                                     |
"""
