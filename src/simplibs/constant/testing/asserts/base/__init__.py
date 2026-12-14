# Inners
from .assert_class_inheritance import assert_class_inheritance
from .assert_instance_creation import assert_instance_creation
from .assert_user_instance_creation import assert_user_instance_creation
from .assert_value_change import assert_value_change


_DESIGN_NOTES = """
# Base Asserts Sub-Package

## Purpose
The shallow asserts.

## Internal Components Registry

| Component                       | Type     | Description                              |
| :------------------------------ | :------- | :--------------------------------------- |
| `assert_class_inheritance`      | Function | The class derives from `SimpleConstant`. |
| `assert_instance_creation`      | Function | Creation with `TestMixin`.               |
| `assert_user_instance_creation` | Function | Creation with the user's mixins.         |
| `assert_value_change`           | Function | A value changes correctly.               |
"""
