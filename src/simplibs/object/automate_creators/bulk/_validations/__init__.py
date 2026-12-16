# Inners
from .raise_bulk_unrecognized_item import raise_bulk_unrecognized_item
from .raise_bulk_unsupported_source import raise_bulk_unsupported_source


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The errors of the orchestrator `create_simple_object_bulk`.

## Internal Components Registry

| Component                       | Type     | Description                                       |
| :------------------------------ | :------- | :------------------------------------------------ |
| `raise_bulk_unrecognized_item`  | Function | The first item of a sequence has no known form.   |
| `raise_bulk_unsupported_source` | Function | The input is neither a sequence nor a string.     |
"""
