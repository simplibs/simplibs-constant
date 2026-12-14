# Inners
from .raise_method_raised_exceptions import raise_method_raised_exceptions
from .raise_method_return_invalid_outcome_type import raise_method_return_invalid_outcome_type


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The errors of the dry run.

## Internal Components Registry

| Component                                  | Type     | Description                    |
| :----------------------------------------- | :------- | :----------------------------- |
| `raise_method_raised_exceptions`           | Function | The method raised.             |
| `raise_method_return_invalid_outcome_type` | Function | The result has the wrong type. |
"""
