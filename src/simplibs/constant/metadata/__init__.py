_DESIGN_NOTES = """
# Metadata Sub-Package

## Purpose
What checks a constant class when it is written, and the atom classes.

## Internal Components Registry

| Component         | Type   | Description                                 |
| :---------------- | :----- | :------------------------------------------ |
| `init_processors` | Folder | Check `_type`, `_default` and `_validate`.  |
| `atom_class`      | Folder | Makes the base class of the instances.      |
| `_validations`    | Folder | The hash and default checks.                |
"""
