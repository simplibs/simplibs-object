# Inners
from .raise_decompose_invalid_outcome_length import raise_decompose_invalid_outcome_length
from .raise_decompose_invalid_item_type import raise_decompose_invalid_item_type


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of the result of `_decompose`.

## Internal Components Registry

| Component                                | Type     | Description                      |
| :--------------------------------------- | :------- | :------------------------------- |
| `raise_decompose_invalid_outcome_length` | Function | Wrong number of items.           |
| `raise_decompose_invalid_item_type`      | Function | An item of the wrong type.       |
"""
