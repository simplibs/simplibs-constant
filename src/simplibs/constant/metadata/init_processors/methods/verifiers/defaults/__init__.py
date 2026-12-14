# Inners
from .verify_defaults import verify_defaults


_DESIGN_NOTES = """
# Defaults Sub-Package

## Purpose
The stage for the defaults the method declares itself. Annotations are not checked here (see `verify_defaults`).

## Internal Components Registry

| Component         | Type     | Description                       |
| :---------------- | :------- | :-------------------------------- |
| `verify_defaults` | Function | The defaults against the contract. |
| `_validations`    | Folder   | Its checks.                       |
"""
