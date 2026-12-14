# Inners
from .process_default_for_constant import process_default_for_constant


_DESIGN_NOTES = """
# Default Sub-Package

## Purpose
The processing of `_default`.

## Internal Components Registry

| Component                      | Type     | Description                                              |
| :----------------------------- | :------- | :------------------------------------------------------- |
| `process_default_for_constant` | Function | The checked default.                                     |
| `_validations`                 | Folder   | The errors about `_default`.                             |
"""
