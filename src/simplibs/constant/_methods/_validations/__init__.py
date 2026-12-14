# Inners
from .raise_type_error import raise_type_error
from .raise_missing_value_error import raise_missing_value_error
from .raise_unexpected_validation_error import raise_unexpected_validation_error
from .raise_validation_error import raise_validation_error
from .raise_invalid_return_error import raise_invalid_return_error


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The errors of the constant's methods.

## Internal Components Registry

| Component                           | Type     | Description                                 |
| :---------------------------------- | :------- | :------------------------------------------ |
| `raise_type_error`                  | Function | A value of the wrong type.                  |
| `raise_missing_value_error`         | Function | `None` where a value is required.           |
| `raise_unexpected_validation_error` | Function | An unexpected exception inside `_validate`. |
| `raise_validation_error`            | Function | A value the rule rejects.                   |
| `raise_invalid_return_error`        | Function | A rule that answers with another type.      |
| `_extract_clean_code_lines`         | Function | Private: the code of the rule, for the fix. |
"""
