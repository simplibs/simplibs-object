# Inners
from .base import (
    assert_class_inheritance,
    assert_instance_creation,
    assert_user_instance_creation,
    assert_value_change,
)
from .methods import (
    assert_calculate_value_method,
    assert_decompose_value_method,
    assert_validate_method,
)
from .mutability import assert_immutable_behavior, assert_mutable_behavior
from .reactivity import assert_reactivity_downward, assert_reactivity_upward


_DESIGN_NOTES = """
# Sub-Package: testing / asserts

## Purpose
The asserts of the test kit for composite classes, grouped by what they check.

## Internal Components Registry

| Component                       | Type     | Description                                                                  |
| :------------------------------ | :------- | :--------------------------------------------------------------------------- |
| `assert_class_inheritance`      | Function | The base class of the tested class.                                          |
| `assert_instance_creation`      | Function | Creating instances; from `simplibs-constant`.                                |
| `assert_user_instance_creation` | Function | Creating instances with the arguments of the user; from `simplibs-constant`. |
| `assert_value_change`           | Function | Changing the value of an instance; from `simplibs-constant`.                 |
| `assert_calculate_value_method` | Function | `calculate_value` gives the value made of the defaults.                      |
| `assert_decompose_value_method` | Function | `decompose_value` splits the default value.                                  |
| `assert_validate_method`        | Function | The `_validate` method; from `simplibs-constant`.                            |
| `assert_immutable_behavior`     | Function | Behavior of an immutable instance; from `simplibs-constant`.                 |
| `assert_mutable_behavior`       | Function | Behavior of a mutable instance; from `simplibs-constant`.                    |
| `assert_reactivity_downward`    | Function | A change of the composite reaches its inners.                                |
| `assert_reactivity_upward`      | Function | A change of an inner reaches the composite.                                  |
| `base`                          | Folder   | The class itself: its base class, its instances and its value.               |
| `methods`                       | Folder   | The methods of a composite class.                                            |
| `mutability`                    | Folder   | Mutable and immutable behavior.                                              |
| `reactivity`                    | Folder   | How a change spreads through the tree.                                       |
"""
