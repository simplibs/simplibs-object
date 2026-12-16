# Inners
from .SimpleObjectMetadataProtocol import SimpleObjectMetadataProtocol


SimpleMetadataLike = SimpleObjectMetadataProtocol
"""Alias of `SimpleObjectMetadataProtocol`: an object shaped like the metadata of a composite."""


_DESIGN_NOTES = """
# SimpleMetadataLike — Anything Shaped Like the Metadata of a Composite

## Purpose
The name for a parameter that accepts the metadata of a composite class, as this layer sees it.

## Notes
- It is an alias, not a new protocol.
"""
