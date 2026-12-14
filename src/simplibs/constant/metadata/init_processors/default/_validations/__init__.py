# Inners
from .exception_info_for_default import exception_info_for_default
from .validate_default_is_defined import validate_default_is_defined
from .validate_default_is_not_none import validate_default_is_not_none
from .validate_default_matches_annotation import validate_default_matches_annotation


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The errors about `_default`.

## Internal Components Registry

| Component                             | Type     | Description                                                  |
| :------------------------------------ | :------- | :----------------------------------------------------------- |
| `validate_default_is_defined`         | Function | `_default` is defined.                                       |
| `validate_default_is_not_none`        | Function | `_default` is not `None`.                                    |
| `validate_default_matches_annotation` | Function | The default fits `_type`.                                    |
| `exception_info_for_default`          | Function | The facts the errors share.                                  |
"""
