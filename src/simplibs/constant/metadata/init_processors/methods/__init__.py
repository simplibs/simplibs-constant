# Inners
from .process_classmethod import process_classmethod


_DESIGN_NOTES = """
# Methods Sub-Package

## Purpose
The verification of a classmethod against its contract.

## Internal Components Registry

| Component             | Type     | Description                           |
| :-------------------- | :------- | :------------------------------------ |
| `process_classmethod` | Function | Verifies the method and runs it once. |
| `verifiers`           | Folder   | The four stages of the verification.  |
"""
