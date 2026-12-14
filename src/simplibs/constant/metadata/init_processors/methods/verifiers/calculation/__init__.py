# Inners
from .verify_calculation import verify_calculation


_DESIGN_NOTES = """
# Calculation Sub-Package

## Purpose
The dry-run stage.

## Internal Components Registry

| Component            | Type     | Description                            |
| :------------------- | :------- | :------------------------------------- |
| `verify_calculation` | Function | Runs the method and checks the result. |
| `_validations`       | Folder   | Its errors.                            |
"""
