# Inners
from .SimpleObjectProtocol import SimpleObjectProtocol


SimpleClassLike = SimpleObjectProtocol
"""Alias of `SimpleObjectProtocol`: an object shaped like a composite class."""


_DESIGN_NOTES = """
# SimpleClassLike — Anything Shaped Like a Composite Class

## Purpose
The name for a parameter that accepts a composite class, as this layer sees it. The functions of this library
annotate with it.

## Like and Type
`Like` names the protocol of this layer. `SimpleClassType` is its pair for the layer below.

## Notes
- It is an alias, not a new protocol.
"""
