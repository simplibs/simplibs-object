# Inners
from .BulkCase import BulkCase
from .create_simple_object_bulk import create_simple_object_bulk


_DESIGN_NOTES = """
# Sub-Package: automate_creators / bulk

## Purpose
Bulk creation of classes: the orchestrator, `BulkCase` and the runners.

## Internal Components Registry

| Component                   | Type     | Description                                                     |
| :-------------------------- | :------- | :-------------------------------------------------------------- |
| `BulkCase`                  | Class    | One class of a bulk creation.                                   |
| `create_simple_object_bulk` | Function | The orchestrator: it recognizes the input and picks the runner. |
| `specific_bulks`            | Folder   | The runners, one for every form of input.                       |
| `_validations`              | Folder   | The errors of the orchestrator.                                 |
"""
