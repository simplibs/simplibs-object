from simplibs.constant.protocols import SimpleConstantProtocol


SimpleClassType = SimpleConstantProtocol
"""Alias of `SimpleConstantProtocol`: the type of any constant or composite class."""


_DESIGN_NOTES = """
# SimpleClassType — The Type of a Constant or Composite Class

## Purpose
The name for a class of the family when all that matters is the shape of a constant, as the layer below sees it.
The inners of a composite are annotated with it, because an inner is a constant or a composite.

## Like and Type
`SimpleClassLike` names the protocol of this layer (a composite class). `SimpleClassType` names the protocol
of the layer under it, `SimpleConstantProtocol` from `simplibs-constant`.

## Notes
- It is an alias, not a new protocol.
"""
