# Inners
from .ATOM_RESERVED_NAMES import ATOM_RESERVED_NAMES
from .VALIDATE_RETURN_HINT import VALIDATE_RETURN_HINT


_DESIGN_NOTES = """
# Constants Sub-Package

## Purpose
The constants of the constant layer.

## Internal Components Registry

| Component             | Type     | Description                         |
| :-------------------- | :------- | :---------------------------------- |
| `ATOM_RESERVED_NAMES` | Constant | The names an atom keeps for itself. |
| `VALIDATE_RETURN_HINT` | Constant | What `_validate` may return.        |
"""
