from typing import TYPE_CHECKING
from simplibs.base import InstanceBase
# Outers
from ...property_builders import create_value_property
from ..._constants import ATOM_RESERVED_NAMES
from ..._writing.copy_atom import copy_atom
from ..._writing.plan_down import plan_down
# Inners
from ._tools import create_atom_init
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetadataLike, AtomInstanceProtocol


def make_atom_class(
    meta: "SimpleMetadataLike",
    *,
    mutable: bool = True,
) -> "AtomInstanceProtocol":
    """Create the base class of an atomic instance.

    Args:
        meta: The metadata of the constant class.
        mutable: Create the mutable variant.

    Returns:
        A class derived from `InstanceBase` and the constant class.
    """

    # 1. The name of the generated class
    base_class_name = (
        f"{meta.class_name}AtomMutableBase"
        if mutable else
        f"{meta.class_name}AtomImmutableBase"
    )

    # 2. Its parents
    class_parents = (InstanceBase, meta.owner_class)

    # 3. Its namespace: markers, slots, initializer and properties
    class_dict = {
        "__module__": meta.owner_class.__module__,
        "_is_mutable": mutable,
        "__metadata__": meta,
        "__instantiable__": True,
        "__reserved_names__": ATOM_RESERVED_NAMES,
        "__slots__": ("_value", "_owner", "_locked"),
        "__init__": create_atom_init(meta, base_class_name),
        "value": create_value_property(meta, mutable=mutable),
        "owner": property(lambda self: self._owner),
        "_copy_values": copy_atom,
    }

    # 4. Only a mutable instance can change its value
    if mutable:
        class_dict["_plan_down"] = plan_down

    # 5. Create the class
    atom_class = type(
        base_class_name,
        class_parents,
        class_dict,
    )
    atom_class: "AtomInstanceProtocol"

    # 6. The class
    return atom_class


_DESIGN_NOTES = """
# make_atom_class — The Base of a Constant's Instances

## Purpose
`build_profile` and `instance_base_class` of the metadata choose between two such classes, one for
mutable and one for immutable instances, and each is made once and kept in the metadata.

## Namespace

| Key | Holds |
| :-- | :---- |
| `_is_mutable` | The variant |
| `__metadata__` | The metadata of the constant class |
| `__instantiable__` | `True`: a runtime class |
| `__reserved_names__` | `ATOM_RESERVED_NAMES` |
| `__module__` | The module of the constant class, so a repr or a traceback names the user's code |
| `__slots__` | `_value`, `_owner`, `_locked` |
| `__init__` | From `create_atom_init` |
| `value`, `owner` | Properties |
| `_plan_down`         | Mutable variant only |
"""
