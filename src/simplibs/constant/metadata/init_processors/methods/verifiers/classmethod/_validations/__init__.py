# Inners
from .validate_method_is_callable import validate_method_is_callable
from .validate_method_is_classmethod import validate_method_is_classmethod


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of the first stage.

## Internal Components Registry

| Component                        | Type     | Description             |
| :------------------------------- | :------- | :---------------------- |
| `validate_method_is_callable`    | Function | The method is callable. |
| `validate_method_is_classmethod` | Function | It is a classmethod.    |
"""
