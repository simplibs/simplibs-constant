from typing import TypeAlias
from types import UnionType

ValidTypes: TypeAlias = type | UnionType
"""A type or a union of types: what `_type` becomes after it is processed."""
