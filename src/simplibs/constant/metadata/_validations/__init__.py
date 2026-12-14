# Inners
from .validate_hashing_for_default import validate_hashing_for_default
from .validate_default_is_accepted_by_rule import validate_default_is_accepted_by_rule


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The check of the default for instances and the check of the default against its rule.

## Internal Components Registry

| Component                              | Type     | Description                                         |
| :------------------------------------- | :------- | :-------------------------------------------------- |
| `validate_hashing_for_default`         | Function | The default of an instance can be hashed.           |
| `validate_default_is_accepted_by_rule` | Function | The rule `_validate` accepts the default.           |
"""
