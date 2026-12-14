# Inners
from .exception_info_for_classmethod import exception_info_for_classmethod
from .expected_structure_for_classmethod import expected_structure_for_classmethod


_DESIGN_NOTES = """
# Exceptions Helpers Sub-Package

## Purpose
What the errors about a classmethod share.

## Internal Components Registry

| Component                            | Type     | Description                              |
| :----------------------------------- | :------- | :--------------------------------------- |
| `exception_info_for_classmethod`     | Function | The class name, method name and context. |
| `expected_structure_for_classmethod` | Function | The example of a correct method.         |
"""
