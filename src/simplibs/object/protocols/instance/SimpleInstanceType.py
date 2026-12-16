from simplibs.constant.protocols import SimpleConstantInstanceProtocol


SimpleInstanceType = SimpleConstantInstanceProtocol
"""Alias of `SimpleConstantInstanceProtocol`: the type of an instance of a constant or composite."""


_DESIGN_NOTES = """
# SimpleInstanceType — The Type of an Instance of a Constant or Composite

## Purpose
The name for an instance when all that matters is that it has a value, as the layer below sees it.

## Like and Type
`SimpleInstanceLike` names the protocol of this layer (a composite instance). `SimpleInstanceType` names the
protocol of the layer under it, `SimpleConstantInstanceProtocol` from `simplibs-constant`.

## Notes
- It is an alias, not a new protocol.
"""
