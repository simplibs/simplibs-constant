# Inners
from .assert_simple_constant import assert_simple_constant
from .asserts import (
    assert_class_inheritance,
    assert_immutable_behavior,
    assert_instance_creation,
    assert_mutable_behavior,
    assert_user_instance_creation,
    assert_validate_method,
    assert_value_change,
)
from .containers import TestMixin

__all__ = [
    # entry point
    "assert_simple_constant",
    # containers
    "TestMixin",
    # detailed asserts
    "assert_class_inheritance",
    "assert_immutable_behavior",
    "assert_instance_creation",
    "assert_mutable_behavior",
    "assert_user_instance_creation",
    "assert_validate_method",
    "assert_value_change",
]


_DESIGN_NOTES = """
# Testing Sub-Package

## Purpose
The test kit for constant classes: one entry point and the single asserts it is built from.

## Domain Folder: `__all__`
It is imported on its own, so it defines `__all__`.

## Internal Components Registry

| Component                       | Type     | Description                                       |
| :------------------------------ | :------- | :------------------------------------------------ |
| `assert_simple_constant`        | Function | The standard suite for a constant class.          |
| `TestMixin`                     | Class    | A mixin that tests the mixin machinery.           |
| `assert_class_inheritance`      | Function | The class derives from `SimpleConstant`.          |
| `assert_user_instance_creation` | Function | An instance can be created.                       |
| `assert_instance_creation`      | Function | An instance with `TestMixin` shows every feature. |
| `assert_value_change`           | Function | A value changes correctly.                        |
| `assert_mutable_behavior`       | Function | The mutable contract.                             |
| `assert_immutable_behavior`     | Function | The immutable contract.                           |
| `assert_validate_method`        | Function | `validate` on valid and invalid input.            |
| `asserts`                       | Folder   | The single asserts.                               |
| `containers`                    | Folder   | `TestMixin`.                                      |
"""
