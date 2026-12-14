# Inners
from .validate_method_has_exact_args_count import validate_method_has_exact_args_count
from .validate_method_not_use_param_placeholders import validate_method_not_use_param_placeholders
from .validate_method_param_match_expected import validate_method_param_match_expected


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of the parameter stage.

## Internal Components Registry

| Component                                    | Type     | Description                         |
| :------------------------------------------- | :------- | :---------------------------------- |
| `validate_method_has_exact_args_count`       | Function | The count of positional parameters. |
| `validate_method_not_use_param_placeholders` | Function | No `*args` or `**kwargs`.           |
| `validate_method_param_match_expected`       | Function | Names and order.                    |
"""
