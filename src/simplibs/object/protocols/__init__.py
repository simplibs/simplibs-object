# Inners
from .alias_typings import InnersMap, InnersTuple, NamesSet, NamesTuple, PathTuple, ValidTypes
from .classes import SimpleObjectProtocol, SimpleObjectMembersProtocol, SimpleClassLike, SimpleClassType
from .metadata import SimpleObjectMetadataProtocol, SimpleMetadataLike
from .instance import (
    InstanceBaseProtocol,
    AtomInstanceProtocol,
    CompositeInstanceProtocol,
    SimpleInstanceBaseProtocol,
    SimpleObjectInstanceProtocol,
    SimpleInstanceLike,
    SimpleInstanceType,
)
from .methods import ClassMethodProtocol, LogicSignature, P, R

__all__ = [
    # aliases
    "InnersMap",
    "InnersTuple",
    "NamesSet",
    "NamesTuple",
    "PathTuple",
    "ValidTypes",
    # classes
    "SimpleObjectProtocol",
    "SimpleObjectMembersProtocol",
    "SimpleClassLike",
    "SimpleClassType",
    # metadata
    "SimpleObjectMetadataProtocol",
    "SimpleMetadataLike",
    # instance
    "InstanceBaseProtocol",
    "AtomInstanceProtocol",
    "CompositeInstanceProtocol",
    "SimpleInstanceBaseProtocol",
    "SimpleObjectInstanceProtocol",
    "SimpleInstanceLike",
    "SimpleInstanceType",
    # methods
    "ClassMethodProtocol",
    "LogicSignature",
    "P",
    "R",
]


_DESIGN_NOTES = """
# Protocols Sub-Package

## Purpose
Protocols and aliases for the annotations of the composite layer. The protocols of `base` and `constant` are re-exported, so one import serves all three.

## Domain Folder: `__all__`
It is imported on its own, and `simplibs-mixins` imports from it.

## Internal Components Registry

| Component       | Type   | Description                                          |
| :-------------- | :----- | :--------------------------------------------------- |
| `alias_typings` | Folder | Aliases for tuples, sets and maps.                   |
| `classes`       | Folder | The shape of a composite class.                      |
| `metadata`      | Folder | The shape of its metadata.                           |
| `instance`      | Folder | The shapes of the instances.                         |
| `methods`       | Folder | `ClassMethodProtocol` and the signature of `_logic`. |
"""
