# Inners
from .base import (
    assert_class_inheritance,
    assert_instance_creation,
    assert_user_instance_creation,
    assert_value_change,
)
from .methods import assert_validate_method
from .mutability import (
    assert_immutable_behavior,
    assert_mutable_behavior,
)


_DESIGN_NOTES = """
# Asserts Sub-Package

## Purpose
The single asserts.

## Internal Components Registry

| Component    | Type   | Description                       |
| :----------- | :----- | :-------------------------------- |
| `base`       | Folder | Class, creation and value change. |
| `methods`    | Folder | `validate`.                       |
| `mutability` | Folder | Mutable and immutable behavior.   |
"""
