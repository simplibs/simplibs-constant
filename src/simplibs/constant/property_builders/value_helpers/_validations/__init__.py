# Inners
from .raise_locked_value_error import raise_locked_value_error


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The error of the setter.

## Internal Components Registry

| Component                  | Type     | Description                   |
| :------------------------- | :------- | :---------------------------- |
| `raise_locked_value_error` | Function | A write to a locked instance. |
"""
