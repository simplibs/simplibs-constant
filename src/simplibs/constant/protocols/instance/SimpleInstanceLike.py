# Inners
from .SimpleConstantInstanceProtocol import SimpleConstantInstanceProtocol


SimpleInstanceLike = SimpleConstantInstanceProtocol
"""Alias of `SimpleConstantInstanceProtocol`: an object shaped like an instance of a constant."""


_DESIGN_NOTES = """
# SimpleInstanceLike — Anything Shaped Like an Instance of a Constant

## Purpose
The name for a parameter that accepts an instance of a constant class, as this layer sees it.

## Notes
- It is an alias, not a new protocol.
- The layer above has its own `SimpleInstanceLike` for its own instances.
"""
