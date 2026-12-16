# Inners
from .make_composite_class import make_composite_class


_DESIGN_NOTES = """
# Composite Class Sub-Package

## Purpose
Makes the base class of a composite's instances.

## Internal Components Registry

| Component              | Type     | Description                                            |
| :--------------------- | :------- | :----------------------------------------------------- |
| `make_composite_class` | Function | The mutable or the immutable composite class.          |
| `_tools`               | Folder   | The initializer, the recalculation and the properties. |
"""
