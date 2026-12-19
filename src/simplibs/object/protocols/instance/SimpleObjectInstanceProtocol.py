from typing import Protocol
from simplibs.base.protocols import SimpleInstanceBaseProtocol
# Inners
from .CompositeInstanceProtocol import CompositeInstanceProtocol


class SimpleObjectInstanceProtocol(
    CompositeInstanceProtocol,
    SimpleInstanceBaseProtocol,
    Protocol
):
    """The shape of an instance made by calling a composite class: a composite with the base markers."""

    # For static typing only
    _is_runtime_protocol = False


_DESIGN_NOTES = """
# SimpleObjectInstanceProtocol — The Shape of an Instance of a Composite Class

## Purpose
What the call of a composite class returns: a composite instance that carries the markers of the base
library (`SimpleInstanceBaseProtocol`). It adds no member of its own.

## Notes
- It is for static typing only (the atom protocol below it is not checkable at run time), so `isinstance`
  with it raises `TypeError`. Use it in annotations.
"""
