from typing import Protocol, runtime_checkable
from simplibs.base.protocols import SimpleInstanceBaseProtocol
# Inners
from .CompositeInstanceProtocol import CompositeInstanceProtocol


@runtime_checkable
class SimpleObjectInstanceProtocol(
    CompositeInstanceProtocol,
    SimpleInstanceBaseProtocol,
    Protocol
):
    """The shape of an instance made by calling a composite class: a composite with the base markers."""


_DESIGN_NOTES = """
# SimpleObjectInstanceProtocol — The Shape of an Instance of a Composite Class

## Purpose
What the call of a composite class returns: a composite instance that carries the markers of the base
library (`SimpleInstanceBaseProtocol`). It adds no member of its own.

## Notes
- It is a runtime-checkable protocol.
"""
