# Inners
from .SimpleConstantProtocol import SimpleConstantProtocol, SimpleConstantMembersProtocol
from .SimpleClassLike import SimpleClassLike
from .SimpleClassType import SimpleClassType


_DESIGN_NOTES = """
# Classes Sub-Package

## Purpose
The protocol of a constant class and its aliases.

## Internal Components Registry

| Component                | Type     | Description                                      |
| :----------------------- | :------- | :----------------------------------------------- |
| `SimpleConstantProtocol` | Protocol | The shape of a constant class.                   |
| `SimpleClassLike`        | Alias    | `SimpleConstantProtocol`, the protocol of this layer. |
| `SimpleClassType`        | Alias    | `SimpleBaseProtocol`, the protocol of the layer below. |
"""
