# Inners
from .validate_type import validate_type
from .validate import validate
from .normalize import normalize
from .bool_or_raise_validate_error import bool_or_raise_validate_error


_DESIGN_NOTES = """
# Methods Sub-Package

## Purpose
The functions behind the public classmethods of `SimpleConstant`; each is named after its method.

## Internal Components Registry

| Component                      | Type     | Description                          |
| :----------------------------- | :------- | :----------------------------------- |
| `validate_type`                | Function | The type check.                      |
| `validate`                     | Function | The type check and the user's rule.  |
| `normalize`                    | Function | The value that may be stored.        |
| `bool_or_raise_validate_error` | Function | A rejection from inside `_validate`. |
| `_validations`                 | Folder   | The errors of these methods.         |
"""
