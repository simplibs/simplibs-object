# Inners
from .create_composite_init import create_composite_init
from .create_properties_for_inners import create_properties_for_inners
from .create_recalculate_inners import create_recalculate_inners
from .create_recalculate_self import create_recalculate_self


_DESIGN_NOTES = """
# Tools Sub-Package

## Purpose
The parts of the composite class.

## Internal Components Registry

| Component                      | Type     | Description                            |
| :----------------------------- | :------- | :------------------------------------- |
| `create_composite_init`        | Function | The `__init__` that builds the inners. |
| `create_properties_for_inners` | Function | The properties of all inners.          |
| `create_recalculate_inners`    | Function | `_recalculate_inners`.                 |
| `create_recalculate_self`      | Function | `_recalculate_self`.                   |
| `_get_inner_instance_class`    | Function | Private: the base class of an inner.   |
"""
