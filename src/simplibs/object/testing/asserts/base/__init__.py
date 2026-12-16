from simplibs.constant.testing import (
    assert_instance_creation,
    assert_user_instance_creation,
    assert_value_change,
)
# Inners
from .assert_class_inheritance import assert_class_inheritance
from .resolve_inner_target import resolve_inner_target


_DESIGN_NOTES = """
# Sub-Package: testing / asserts / base

## Purpose
The asserts about the class itself: its base class, the creation of its instances and the change of its value.

## Internal Components Registry

| Component                       | Type      | Description                                                             |
| :------------------------------ | :-------- | :---------------------------------------------------------------------- |
| `assert_instance_creation`      | Re-export | Re-exported from `simplibs-constant`.                                   |
| `assert_user_instance_creation` | Re-export | Re-exported from `simplibs-constant`.                                   |
| `assert_value_change`           | Re-export | Re-exported from `simplibs-constant`.                                   |
| `assert_class_inheritance`      | Function  | The base class of the tested class: `SimpleConstant` or `SimpleObject`. |
| `resolve_inner_target`          | Function  | The inner instance and the value that an `InnerValue` points at.        |
"""
