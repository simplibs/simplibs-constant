# Inners
from .create_value_getter import create_value_getter
from .create_value_setter import create_value_setter


_DESIGN_NOTES = """
# Value Helpers Sub-Package

## Purpose
The parts of the `value` property.

## Internal Components Registry

| Component             | Type     | Description                                                           |
| :-------------------- | :------- | :-------------------------------------------------------------------- |
| `create_value_getter` | Function | The getter.                                                           |
| `create_value_setter` | Function | The setter.                                                           |
| `_validations`        | Folder   | The lock error.                                                       |
"""
