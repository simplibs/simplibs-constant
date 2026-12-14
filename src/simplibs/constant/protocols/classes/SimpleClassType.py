from simplibs.base.protocols import SimpleBaseProtocol


SimpleClassType = SimpleBaseProtocol
"""Alias of `SimpleBaseProtocol`: the type of any declarative class."""


_DESIGN_NOTES = """
# SimpleClassType — The Type of Any Declarative Class

## Purpose
The name for a class of the family when all that matters is the base shape, as the layer below sees it.

## Like and Type
`SimpleClassLike` names the protocol of this layer (a constant class). `SimpleClassType` names the protocol
of the layer under it, `SimpleBaseProtocol` from `simplibs-base`.

## Notes
- It is an alias, not a new protocol.
"""
