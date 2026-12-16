# Inners
from .random_data_filler import random_data_filler
from .randomize_value import randomize_value


_DESIGN_NOTES = """
# Testing Tools Sub-Package

## Purpose
Provides fuzzing engines and random value generation utilities for populating `SimpleConstant`
and `SimpleObject` instance trees with schema-compliant test data. They lie in `testing`, as tools of the
developer and not of the code that runs.

## Internal Components Registry

| Component            | Type     | Description                                                               |
| :------------------- | :------- | :------------------------------------------------------------------------ |
| `random_data_filler` | Function | Recursively fills an entire object tree with valid random data.           |
| `randomize_value`    | Function | Generates and assigns a valid random value to a single leaf instance.     |
"""
