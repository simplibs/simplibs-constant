# Inners
from .SimpleConstantProtocol import SimpleConstantProtocol


SimpleClassLike = SimpleConstantProtocol
"""Alias of `SimpleConstantProtocol`: an object shaped like a constant class."""


_DESIGN_NOTES = """
# SimpleClassLike — Anything Shaped Like a Constant Class

## Purpose
The name for a parameter that accepts a constant class, as this layer sees it. The functions of this library
annotate with it, and the layer above has its own `SimpleClassLike` for its own classes.

## Like and Type
`Like` names the protocol of this layer. `SimpleClassType` is its pair for the layer below.

## Notes
- It is an alias, not a new protocol.
"""
