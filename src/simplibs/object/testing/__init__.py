# Inners
from .assert_simple_object import assert_simple_object
from .asserts import (
    assert_calculate_value_method,
    assert_class_inheritance,
    assert_decompose_value_method,
    assert_immutable_behavior,
    assert_instance_creation,
    assert_mutable_behavior,
    assert_reactivity_downward,
    assert_reactivity_upward,
    assert_user_instance_creation,
    assert_validate_method,
    assert_value_change,
)
from .containers import InnerValue, ObjectCase, TestMixin
from .tools import random_data_filler, randomize_value


__all__ = (
    # Top-Level Entry Point
    "assert_simple_object",
    # Containers
    "InnerValue",
    "ObjectCase",
    "TestMixin",
    # Test Data Tools
    "random_data_filler",
    "randomize_value",
    # Detailed Asserts
    "assert_calculate_value_method",
    "assert_class_inheritance",
    "assert_decompose_value_method",
    "assert_immutable_behavior",
    "assert_instance_creation",
    "assert_mutable_behavior",
    "assert_reactivity_downward",
    "assert_reactivity_upward",
    "assert_user_instance_creation",
    "assert_validate_method",
    "assert_value_change",
)


_DESIGN_NOTES = """
# Sub-Package: testing

## Purpose
The test kit for composite classes: the asserts, the containers that describe a test, and the tools for test data.

## Internal Components Registry

| Component                       | Type     | Description                                                                                     |
| :------------------------------ | :------- | :---------------------------------------------------------------------------------------------- |
| `assert_simple_object`          | Function | Unified master test runner executing shallow, deep, and parameter assertions on object classes. |
| `assert_calculate_value_method` | Function | `calculate_value` gives the value made of the defaults.                                         |
| `assert_class_inheritance`      | Function | The base class of the tested class.                                                             |
| `assert_decompose_value_method` | Function | `decompose_value` splits the default value.                                                     |
| `assert_immutable_behavior`     | Function | Behavior of an immutable instance; from `simplibs-constant`.                                    |
| `assert_instance_creation`      | Function | Creating instances; from `simplibs-constant`.                                                   |
| `assert_mutable_behavior`       | Function | Behavior of a mutable instance; from `simplibs-constant`.                                       |
| `assert_reactivity_downward`    | Function | A change of the composite reaches its inners.                                                   |
| `assert_reactivity_upward`      | Function | A change of an inner reaches the composite.                                                     |
| `assert_user_instance_creation` | Function | Creating instances with the arguments of the user; from `simplibs-constant`.                    |
| `assert_validate_method`        | Function | The `_validate` method; from `simplibs-constant`.                                               |
| `assert_value_change`           | Function | Changing the value of an instance; from `simplibs-constant`.                                    |
| `InnerValue`                    | Class    | A path to a nested value and the value to set.                                                  |
| `ObjectCase`                    | Class    | A reusable description of a class to test.                                                      |
| `TestMixin`                     | Class    | A mixin for tests; from `simplibs-constant`.                                                    |
| `asserts`                       | Folder   | The asserts, grouped by what they check.                                                        |
| `containers`                    | Folder   | The containers that describe a test.                                                            |
"""
