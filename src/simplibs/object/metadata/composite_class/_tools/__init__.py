# Inners
from .create_copy_values import create_copy_values
from .create_composite_init import create_composite_init
from .create_properties_for_inners import create_properties_for_inners
from .create_plan_down import create_plan_down
from .create_compose import create_compose
from .create_set_inners import create_set_inners


_DESIGN_NOTES = """
# Tools Sub-Package

## Purpose
The parts of the composite class.

## Internal Components Registry

| Component                      | Type     | Description                            |
| :----------------------------- | :------- | :------------------------------------- |
| `create_composite_init`        | Function | The `__init__` that builds the inners. |
| `create_properties_for_inners` | Function | The properties of all inners.          |
| `create_plan_down`    | Function | `_plan_down`.                 |
| `create_compose`      | Function | `_compose`.                   |
| `create_set_inners`   | Function | `set_inners`.                 |
| `_get_inner_instance_class`    | Function | Private: the base class of an inner.   |
"""
