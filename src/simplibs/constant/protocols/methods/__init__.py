# Inners
from .ClassMethodProtocol import ClassMethodProtocol


_DESIGN_NOTES = """
# Methods Sub-Package

## Purpose
The protocol of a bound classmethod.

## Internal Components Registry

| Component             | Type     | Description                                            |
| :-------------------- | :------- | :----------------------------------------------------- |
| `ClassMethodProtocol` | Protocol | A method bound to its class.                           |
| `FunctionProtocol`    | Protocol | Private to the folder: the function inside the method. |
"""
