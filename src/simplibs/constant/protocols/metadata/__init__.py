# Inners
from .SimpleConstantMetadataProtocol import SimpleConstantMetadataProtocol
from .SimpleMetadataLike import SimpleMetadataLike


_DESIGN_NOTES = """
# Metadata Sub-Package

## Purpose
The protocol of the metadata of a constant class and its alias.

## Internal Components Registry

| Component                        | Type     | Description                           |
| :------------------------------- | :------- | :------------------------------------ |
| `SimpleConstantMetadataProtocol` | Protocol | The shape of the metadata.            |
| `SimpleMetadataLike`             | Alias    | `SimpleConstantMetadataProtocol`.     |
"""
