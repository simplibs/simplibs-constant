# Inners
from . import settings
from .SimpleConstant import SimpleConstant
from .SimpleConstantMetadata import SimpleConstantMetadata
from .automate_creators import create_constant_class

__all__ = [
    "settings",
    "SimpleConstant",
    "SimpleConstantMetadata",
    "create_constant_class",
]


_DESIGN_NOTES = """
# simplibs-constant — Package Root

## Purpose
The constant layer of the object family: a value of one type, with a default and an optional rule. `object` builds on it.

## What the Root Exports
What a person who writes constant classes works with: the two classes, the creator `create_constant_class`
and the `settings` module. `protocols` and `testing` have their own `__all__` and are imported on their own
(`from simplibs.constant.testing import ...`). `shared_api` is the entrance for the layers built on this
library.

## Internal Components Registry

| Component                | Type     | Description                                                        |
| :----------------------- | :------- | :----------------------------------------------------------------- |
| `SimpleConstant`         | Class    | Base class of every constant.                                      |
| `SimpleConstantMetadata` | Class    | The metadata of a constant class.                                  |
| `create_constant_class`  | Function | The creator of constant classes (lives in `automate_creators`).    |
| `settings`               | Folder   | The log of value changes (own `__all__`).                          |
| `protocols`              | Folder   | Protocols and aliases for annotations (own `__all__`).             |
| `testing`                | Folder   | The test kit for constant classes (own `__all__`).                 |
| `shared_api`             | Folder   | What the layers built on this library may import (own `__all__`).  |
| `automate_creators`      | Folder   | `create_constant_class`, the creator of constant classes.          |
| `_methods`               | Folder   | The functions behind the public classmethods of `SimpleConstant`.  |
| `metadata`               | Folder   | The processors that check a constant class when it is written.     |
| `property_builders`      | Folder   | The builders of the `value` property.                              |
| `_constants`             | Folder   | `ATOM_RESERVED_NAMES`.                                             |
"""
