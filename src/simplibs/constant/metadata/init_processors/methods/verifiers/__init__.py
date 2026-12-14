_DESIGN_NOTES = """
# Verifiers Sub-Package

## Purpose
The four stages `process_classmethod` runs.

## Internal Components Registry

| Component                  | Type   | Description                                                             |
| :------------------------- | :----- | :---------------------------------------------------------------------- |
| `classmethod`              | Folder | Callable, a classmethod.                                                |
| `params`                   | Folder | Names, count, no placeholders.                                          |
| `defaults`                 | Folder | The defaults the method declares.                                       |
| `calculation`              | Folder | The dry run.                                                            |
| `_exceptions_helpers`      | Folder | The facts and the example the errors share.                             |

## Layering & Design
Each stage is imported on its own; the sub-package re-exports nothing.
"""
