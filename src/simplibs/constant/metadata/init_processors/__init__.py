_DESIGN_NOTES = """
# Init Processors Sub-Package

## Purpose
The checks of `_type`, `_default` and `_validate`, run by `SimpleConstantMetadata` when a class is written.

## Internal Components Registry

| Component | Type   | Description                              |
| :-------- | :----- | :--------------------------------------- |
| `type`    | Folder | `process_type`.                          |
| `default` | Folder | `process_default_for_constant`.          |
| `methods` | Folder | `process_classmethod` and its verifiers. |

## Layering & Design
Each folder is imported on its own; the sub-package re-exports nothing.
"""
