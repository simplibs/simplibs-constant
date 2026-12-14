from typing import Protocol, Any, runtime_checkable, TYPE_CHECKING, Callable
from simplibs.base.protocols import SimpleBaseMetadataProtocol
# Annotations
if TYPE_CHECKING:
    from ..instance import AtomInstanceProtocol
    from ..alias_typings import ValidTypes


@runtime_checkable
class SimpleConstantMetadataProtocol(
    SimpleBaseMetadataProtocol,
    Protocol
):
    """The shape of the metadata of a constant class.

    Attributes:
        value_type: The type of the value.
        default: The default value.
        validate: The verified `_validate` classmethod.
        value_type_name: The type as text.
        is_constant: Always `True`.
    """

    value_type: "ValidTypes"
    default: Any
    validate: Callable
    value_type_name: str
    is_constant: bool
    _atom_class_mutable: "AtomInstanceProtocol"
    _atom_class_immutable: "AtomInstanceProtocol"

    @property
    def atom_class_mutable(self) -> "AtomInstanceProtocol":
        """The atom class of mutable instances."""
        ...

    @property
    def atom_class_immutable(self) -> "AtomInstanceProtocol":
        """The atom class of immutable instances."""
        ...


_DESIGN_NOTES = """
# SimpleConstantMetadataProtocol — The Shape of the Metadata

## Purpose
The fields and the two atom-class properties of `SimpleConstantMetadata`, for annotations that must
not import the class.
"""
