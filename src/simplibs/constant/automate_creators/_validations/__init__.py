# Inners
from .raise_creator_validate_not_valid import raise_creator_validate_not_valid
from .validate_class_name_is_str import validate_class_name_is_str
from .validate_constant_has_default import validate_constant_has_default


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of the creator.

## Internal Components Registry

| Component                       | Type     | Description                           |
| :------------------------------ | :------- | :------------------------------------ |
| `raise_creator_validate_not_valid` | Function | The rule cannot be used.             |
| `validate_class_name_is_str`    | Function | The class name is a non-empty string. |
| `validate_constant_has_default` | Function | The default is a real value.          |
"""
