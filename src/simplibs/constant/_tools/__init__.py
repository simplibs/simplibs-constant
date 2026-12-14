# Inners
from .format_type_name import format_type_name

__all__ = ["format_type_name"]


_DESIGN_NOTES = """
# Tools Sub-Package

## Purpose
Small private helpers that several parts of the library share.

## Internal Components Registry

| Component          | Type     | Description                                  |
| :----------------- | :------- | :------------------------------------------- |
| `format_type_name` | Function | One way to write a type (or a union) as text. |
"""
