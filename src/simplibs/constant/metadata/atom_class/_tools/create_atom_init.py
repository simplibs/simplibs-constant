from typing import TYPE_CHECKING, Callable
from simplibs.sentinels import UNSET
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike, SimpleInstanceLike


def create_atom_init(
    meta: "SimpleMetadataLike",
    base_class_name: str,
) -> Callable:
    """Create the `__init__` of the atom class.

    Args:
        meta: The metadata of the constant class.
        base_class_name: Name of the generated class, for the qualified name.

    Returns:
        An `__init__` that sets the default value, no owner, unlocked, and runs `init_mixins`.
    """

    # 1. The initializer
    def __init__(self: "SimpleInstanceLike") -> None:
        self._value = meta.default
        self._owner = UNSET
        self._locked = False
        self.init_mixins()

    # 2. Give it the name of a method of the generated class
    __init__.__name__ = "__init__"
    __init__.__qualname__ = f"{base_class_name}.__init__"
    __init__.__annotations__ = {"return": None}

    # 3. The initializer
    return __init__


_DESIGN_NOTES = """
# create_atom_init — The Initializer of an Atom

## Purpose
Creates a function, because the default value comes from the metadata of each class. The three slots
are set, and `init_mixins()` then lets the mixins initialize their own slots.

## Names
`__name__` and `__qualname__` are set so tracebacks and `help()` show the generated class.
"""
