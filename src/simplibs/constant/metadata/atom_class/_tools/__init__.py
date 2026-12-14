# Inners
from .create_atom_init import create_atom_init
from .create_root_value_setter import create_root_value_setter


_DESIGN_NOTES = """
# Tools Sub-Package

## Purpose
The parts of the atom class.

## Internal Components Registry

| Component                  | Type     | Description                     |
| :------------------------- | :------- | :------------------------------ |
| `create_atom_init`         | Function | The `__init__` of the atom.     |
| `create_root_value_setter` | Function | The method that stores a value. |
"""
