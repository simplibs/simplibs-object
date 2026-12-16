from simplibs.constant.testing import assert_validate_method
# Inners
from .assert_calculate_value_method import assert_calculate_value_method
from .assert_decompose_value_method import assert_decompose_value_method


_DESIGN_NOTES = """
# Sub-Package: testing / asserts / methods

## Purpose
The asserts of the methods of a composite class.

## Internal Components Registry

| Component                       | Type      | Description                                                                                           |
| :------------------------------ | :-------- | :---------------------------------------------------------------------------------------------------- |
| `assert_validate_method`        | Re-export | Re-exported from `simplibs-constant`.                                                                 |
| `assert_calculate_value_method` | Function  | Assert that the composite class method ``calculate_value`` computes values matching default metadata. |
| `assert_decompose_value_method` | Function  | Assert that the composite class method ``decompose_value`` correctly decomposes default values.       |
"""
