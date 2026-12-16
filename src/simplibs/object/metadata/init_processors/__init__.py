_DESIGN_NOTES = """
# Init Processors Sub-Package

## Purpose
The checks of `_inners`, `_logic`, `_decompose` and of the default, run by `SimpleObjectMetadata`.

## Internal Components Registry

| Component | Type   | Description                                 |
| :-------- | :----- | :------------------------------------------ |
| `default` | Folder | A composite has no `_default`.              |
| `inners`  | Folder | `process_inners` and the names in the tree. |
| `methods` | Folder | The verification of the methods.            |

## Layering & Design
Each folder is imported on its own; the sub-package re-exports nothing.
"""
