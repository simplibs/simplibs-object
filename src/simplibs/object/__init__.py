# Inners
from .SimpleObject import SimpleObject
from .automate_creators import (
    BulkCase,
    create_object_class,
    create_simple_object,
    create_simple_object_bulk,
)

__all__ = [
    "SimpleObject",
    "create_simple_object",
    "create_object_class",
    "create_simple_object_bulk",
    "BulkCase",
]


_DESIGN_NOTES = """
# simplibs-object — Package Root

## Purpose
The composite layer of the object family: a value made of inner constants and composites. `mixins` builds on it.

## What the Root Exports
What a person who writes composite classes works with: `SimpleObject` and the creators from `automate_creators`
(`create_simple_object`, `create_object_class`, `create_simple_object_bulk` and its `BulkCase`). The creator of
constant classes, `create_constant_class`, lives in `simplibs-constant`. `protocols` and `testing` have their
own `__all__` and are imported on their own (`from simplibs.object.testing import ...`); the tools for test
data are part of `testing`. `shared_api` is the entrance for the layers built on this library.

## Internal Components Registry

| Component              | Type     | Description                                                                      |
| :--------------------- | :------- | :------------------------------------------------------------------------------- |
| `SimpleObject`         | Class    | Base class of every composite.                                                   |
| `SimpleObjectMetadata` | Class    | The metadata of a composite class (imported from its file).                      |
| `create_simple_object` | Function | The creator of a constant or a composite class (lives in `automate_creators`).     |
| `create_object_class`  | Function | The creator of a composite class (lives in `automate_creators`).                   |
| `create_simple_object_bulk` | Function | The creator of many classes at once (lives in `automate_creators`).           |
| `BulkCase`             | Class    | One class of a bulk creation (lives in `automate_creators`).                       |
| `protocols`            | Folder   | Protocols and aliases for annotations (own `__all__`).                           |
| `testing`              | Folder   | The test kit for composite classes, with the test data tools (own `__all__`).    |
| `shared_api`           | Folder   | What the layers built on this library may import (own `__all__`).                |
| `automate_creators`    | Folder   | Creators of composite classes.                                                   |
| `_methods`             | Folder   | The functions behind `calculate_value` and `decompose_value`.                    |
| `_validations`         | Folder   | The error shared by `_methods` and the property builders.                        |
| `metadata`             | Folder   | The processors that check a class when it is written, and the composite classes. |
| `property_builders`    | Folder   | The property builders (reached through `shared_api`).                            |
| `_constants`           | Folder   | `COMPOSITE_RESERVED_NAMES` and `INNER_FORBIDDEN_NAMES`.                          |
"""
