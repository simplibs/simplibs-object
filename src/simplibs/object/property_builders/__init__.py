# Inners
from .create_composite_value_property import create_composite_value_property
from .create_properties_for_inner import create_properties_for_inner
from .create_instance_property import create_instance_property


_DESIGN_NOTES = """
# Property Builders Sub-Package

## Purpose
Builds the properties of a composite and of its inners.

## Internal Components Registry

| Component                         | Type     | Description                                                  |
| :-------------------------------- | :------- | :----------------------------------------------------------- |
| `create_composite_value_property` | Function | The `value` property of a composite.                         |
| `create_properties_for_inner`     | Function | The two properties of one inner (used by `simplibs-mixins`). |
| `create_instance_property`        | Function | The read-only instance property.                             |
| `value_helpers`                   | Folder   | The composite setter.                                        |
"""
