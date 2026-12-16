from simplibs.constant.protocols import ClassMethodProtocol
# Inners
from .LogicSignature import LogicSignature, P, R


_DESIGN_NOTES = """
# Methods Sub-Package

## Purpose
The protocols of the methods.

## Internal Components Registry

| Component             | Type      | Description                                                    |
| :-------------------- | :-------- | :------------------------------------------------------------- |
| `LogicSignature`      | Protocol  | A class whose `_logic` has the parameters `P` and returns `R`. |
| `P`                   | ParamSpec | The parameters of `_logic`.                                    |
| `R`                   | TypeVar   | The return type of `_logic`.                                   |
| `ClassMethodProtocol` | Protocol  | Re-exported from `simplibs-constant`.                          |
"""
