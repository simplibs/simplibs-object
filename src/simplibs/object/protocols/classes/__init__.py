# Inners
from .SimpleObjectProtocol import SimpleObjectProtocol, SimpleObjectMembersProtocol
from .SimpleClassLike import SimpleClassLike
from .SimpleClassType import SimpleClassType


_DESIGN_NOTES = """
# Classes Sub-Package

## Purpose
The protocol of a composite class and its aliases.

## Internal Components Registry

| Component              | Type     | Description                                            |
| :--------------------- | :------- | :----------------------------------------------------- |
| `SimpleObjectProtocol` | Protocol | The shape of a composite class.                        |
| `SimpleClassLike`      | Alias    | `SimpleObjectProtocol`, the protocol of this layer.    |
| `SimpleClassType`      | Alias    | `SimpleConstantProtocol`, the protocol of the layer below. |
"""
