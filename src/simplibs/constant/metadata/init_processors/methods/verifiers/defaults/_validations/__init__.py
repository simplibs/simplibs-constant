# Inners
from .validate_args_default_is_allowed import validate_args_default_is_allowed
from .validate_args_default_matches import validate_args_default_matches
from .validate_args_defaults import validate_args_defaults
from .validate_kwargs_defaults import validate_kwargs_defaults


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The checks of the defaults stage.

## Internal Components Registry

| Component                         | Type     | Description                               |
| :-------------------------------- | :------- | :---------------------------------------- |
| `validate_args_defaults`          | Function | Defaults of positional parameters.        |
| `validate_args_default_is_allowed`| Function | The contract expects a default at all.    |
| `validate_args_default_matches`   | Function | The default is the expected one.          |
| `validate_kwargs_defaults`        | Function | Defaults of keyword-only parameters.      |
"""
