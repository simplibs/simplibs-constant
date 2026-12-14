from simplibs.base import InstanceBase


ATOM_RESERVED_NAMES = InstanceBase.__reserved_names__ | frozenset({
    "_value",
    "value",
    "_owner",
    "owner",
    "_locked",
    "_is_mutable",
    "_root_value_setter",
    "_type",
    "_default",
    "_validate",
    "__instantiable__",
    "__reserved_names__",
    "validate_type",
    "validate",
    "is_valid",
    "normalize",
    "bool_or_raise_validate_error",
})
"""The reserved names of an atom: those of `InstanceBase` and the members of the atom class."""


_DESIGN_NOTES = """
# ATOM_RESERVED_NAMES — Names an Atom Keeps for Itself

## Purpose
The names of `InstanceBase.__reserved_names__` plus the slots, properties and methods of an atom of
a constant. A mixin may not define them, and `check_reserved_names` compares against this set.

## Shared API
Part of `shared_api`: a layer above extends it with the names of its own instance.

"""
