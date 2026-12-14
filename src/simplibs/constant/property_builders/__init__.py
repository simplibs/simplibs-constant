# Inners
from .create_value_property import create_value_property


_DESIGN_NOTES = """
# Property Builders Sub-Package

## Purpose
Builds the `value` property.

## Internal Components Registry

| Component               | Type     | Description                                |
| :---------------------- | :------- | :----------------------------------------- |
| `create_value_property` | Function | The property, read-only or with a setter.  |
| `value_helpers`         | Folder   | The getter, the setter and the lock error. |
"""
