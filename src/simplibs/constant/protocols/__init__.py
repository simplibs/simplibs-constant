# Inners
from . import alias_typings
from .alias_typings import PathTuple, ValidTypes
from .classes import SimpleConstantProtocol, SimpleConstantMembersProtocol, SimpleClassLike, SimpleClassType
from .metadata import (
    SimpleConstantMetadataProtocol,
    SimpleMetadataLike,
)
from .instance import (
    InstanceBaseProtocol,
    AtomInstanceProtocol,
    SimpleConstantInstanceProtocol,
    SimpleInstanceBaseProtocol,
    SimpleInstanceLike,
    SimpleInstanceType,
)
from .methods import ClassMethodProtocol

__all__ = [
    # aliases
    "alias_typings",
    "PathTuple",
    "ValidTypes",
    # classes
    "SimpleConstantProtocol",
    "SimpleConstantMembersProtocol",
    "SimpleClassLike",
    "SimpleClassType",
    # metadata
    "SimpleConstantMetadataProtocol",
    "SimpleMetadataLike",
    # instance
    "InstanceBaseProtocol",
    "AtomInstanceProtocol",
    "SimpleConstantInstanceProtocol",
    "SimpleInstanceBaseProtocol",
    "SimpleInstanceLike",
    "SimpleInstanceType",
    # methods
    "ClassMethodProtocol",
]


_DESIGN_NOTES = """
# Protocols Sub-Package

## Purpose
Protocols and aliases for the annotations of the constant layer. The protocols of `simplibs-base` are re-exported here, so one import serves both.

## Domain Folder: `__all__`
It is imported on its own, so it defines `__all__`.

## Internal Components Registry

| Component       | Type   | Description                               |
| :-------------- | :----- | :---------------------------------------- |
| `alias_typings` | Folder | `PathTuple` and `ValidTypes`.             |
| `classes`       | Folder | The shape of a constant class.            |
| `metadata`      | Folder | The shape of its metadata.                |
| `instance`      | Folder | The shapes of an atom and of an instance. |
| `methods`       | Folder | The shape of a bound classmethod.         |
"""
