# Inners
from .SimpleConstantInstanceProtocol import SimpleConstantInstanceProtocol


SimpleInstanceType = SimpleConstantInstanceProtocol
"""Alias of `SimpleConstantInstanceProtocol`: the type of an instance of a constant."""


_DESIGN_NOTES = """
# SimpleInstanceType — The Type of an Instance of a Constant

## Purpose
The name for the type of an instance that has a value.

## Like and Type
Unlike `SimpleClassType`, it does not point one layer down. `simplibs-base` has instance protocols
(`InstanceBaseProtocol`, `SimpleInstanceBaseProtocol`) but none with a `value`, so here `Type` and `Like` name
the same protocol.

## Notes
- It is an alias, not a new protocol.
"""
