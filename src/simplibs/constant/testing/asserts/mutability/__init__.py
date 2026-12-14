# Inners
from .assert_immutable_behavior import assert_immutable_behavior
from .assert_mutable_behavior import assert_mutable_behavior


_DESIGN_NOTES = """
# Mutability Asserts Sub-Package

## Purpose
The asserts of the mutability contract.

## Internal Components Registry

| Component                   | Type     | Description                                               |
| :-------------------------- | :------- | :-------------------------------------------------------- |
| `assert_immutable_behavior` | Function | An immutable instance refuses writes.                     |
| `assert_mutable_behavior`   | Function | A mutable instance accepts writes and keeps its identity. |
"""
