# Inners
from .SimpleConstantMetadataProtocol import SimpleConstantMetadataProtocol


SimpleMetadataLike = SimpleConstantMetadataProtocol
"""Alias of `SimpleConstantMetadataProtocol`: an object shaped like the metadata of a constant."""


_DESIGN_NOTES = """
# SimpleMetadataLike — Anything Shaped Like the Metadata of a Constant

## Purpose
The name for a parameter that accepts the metadata of a constant class, as this layer sees it.

## Notes
- It is an alias, not a new protocol.
- The layer above has its own `SimpleMetadataLike` for its own metadata.
"""
