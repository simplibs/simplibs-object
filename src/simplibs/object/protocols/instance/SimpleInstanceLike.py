# Inners
from .SimpleObjectInstanceProtocol import SimpleObjectInstanceProtocol


SimpleInstanceLike = SimpleObjectInstanceProtocol
"""Alias of `SimpleObjectInstanceProtocol`: an object shaped like an instance of a composite."""


_DESIGN_NOTES = """
# SimpleInstanceLike — Anything Shaped Like an Instance of a Composite

## Purpose
The name for a parameter that accepts an instance of a composite class, as this layer sees it.

## Notes
- It is an alias, not a new protocol.
"""
