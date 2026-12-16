# Inners
from .create_object_class import create_object_class
from .create_simple_object import create_simple_object
from .bulk import BulkCase, create_simple_object_bulk


_DESIGN_NOTES = """
# Sub-Package: automate_creators

## Purpose
The creators of constant and composite classes from plain arguments, and in bulk.

## Internal Components Registry

| Component                   | Type     | Description                                                  |
| :-------------------------- | :------- | :----------------------------------------------------------- |
| `create_object_class`       | Function | The creator of a composite class.                            |
| `create_simple_object`      | Function | The creator of a constant or a composite class.              |
| `BulkCase`                  | Class    | One class of a bulk creation.                                |
| `create_simple_object_bulk` | Function | The creator of many classes at once.                         |
| `_helpers`                  | Folder   | The steps of the creators.                                   |
| `_validations`              | Folder   | The checks of the arguments of the creators.                 |
| `bulk`                      | Folder   | Bulk creation: the orchestrator, `BulkCase` and the runners. |
"""
