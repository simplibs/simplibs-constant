# Inners
from .create_constant_class import create_constant_class


_DESIGN_NOTES = """
# Automate Creators Sub-Package

## Purpose
Creates constant classes from plain arguments.

## Internal Components Registry

| Component               | Type     | Description                                                     |
| :---------------------- | :------- | :-------------------------------------------------------------- |
| `create_constant_class` | Function | Creates a `SimpleConstant` subclass.                            |
| `_helpers`              | Folder   | `process_validate`.                                                               |
| `_validations`          | Folder   | The checks of the creator.                                      |
"""
