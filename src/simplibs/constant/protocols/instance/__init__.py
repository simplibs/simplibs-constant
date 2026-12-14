from simplibs.base.protocols import InstanceBaseProtocol, SimpleInstanceBaseProtocol
# Inners
from .AtomInstanceProtocol import AtomInstanceProtocol
from .SimpleConstantInstanceProtocol import SimpleConstantInstanceProtocol
from .SimpleInstanceLike import SimpleInstanceLike
from .SimpleInstanceType import SimpleInstanceType


_DESIGN_NOTES = """
# Instance Sub-Package

## Purpose
The protocols of an instance of a constant and their aliases.

## Internal Components Registry

| Component                        | Type     | Description                       |
| :------------------------------- | :------- | :-------------------------------- |
| `AtomInstanceProtocol`           | Protocol | The shape of an atom.             |
| `SimpleConstantInstanceProtocol` | Protocol | An atom with the base markers.    |
| `SimpleInstanceLike`             | Alias    | `SimpleConstantInstanceProtocol`. |
| `SimpleInstanceType`             | Alias    | `SimpleConstantInstanceProtocol`. |
| `InstanceBaseProtocol`           | Protocol | Re-exported from `simplibs-base`. |
| `SimpleInstanceBaseProtocol`     | Protocol | Re-exported from `simplibs-base`. |
"""
