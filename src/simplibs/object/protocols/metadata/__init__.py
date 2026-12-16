# Inners
from .SimpleObjectMetadataProtocol import SimpleObjectMetadataProtocol
from .SimpleMetadataLike import SimpleMetadataLike


_DESIGN_NOTES = """
# Metadata Sub-Package

## Purpose
The protocol of the metadata of a composite class and its alias.

## Internal Components Registry

| Component                      | Type     | Description                     |
| :----------------------------- | :------- | :------------------------------ |
| `SimpleObjectMetadataProtocol` | Protocol | The shape of the metadata.      |
| `SimpleMetadataLike`           | Alias    | `SimpleObjectMetadataProtocol`. |
"""
