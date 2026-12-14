# Inners
from .make_atom_class import make_atom_class


_DESIGN_NOTES = """
# Atom Class Sub-Package

## Purpose
Makes the base class of a constant's instances.

## Internal Components Registry

| Component         | Type     | Description                              |
| :---------------- | :------- | :--------------------------------------- |
| `make_atom_class` | Function | The mutable or the immutable atom class. |
| `_tools`          | Folder   | The initializer and the value setter.    |
"""
