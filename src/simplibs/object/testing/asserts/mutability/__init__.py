from simplibs.constant.testing import assert_immutable_behavior, assert_mutable_behavior


_DESIGN_NOTES = """
# Sub-Package: testing / asserts / mutability

## Purpose
The asserts of the behavior of mutable and immutable instances.

## Internal Components Registry

| Component                   | Type      | Description                           |
| :-------------------------- | :-------- | :------------------------------------ |
| `assert_immutable_behavior` | Re-export | Re-exported from `simplibs-constant`. |
| `assert_mutable_behavior`   | Re-export | Re-exported from `simplibs-constant`. |
"""
