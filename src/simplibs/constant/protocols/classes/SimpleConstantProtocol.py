from typing import Protocol, Any, runtime_checkable, TYPE_CHECKING
from simplibs.base.protocols import SimpleBaseProtocol
# Annotations
if TYPE_CHECKING:
    from ..alias_typings import ValidTypes


class SimpleConstantMembersProtocol(
    Protocol
):
    """The members of `SimpleConstantProtocol` that an instance has too, without the call of the class."""

    meta: "SimpleMetadataLike"

    _type: "ValidTypes"
    _default: Any

    @classmethod
    def _validate(
        cls,
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool | None:
        """The rule of the constant."""
        ...

    @classmethod
    def validate_type(
        cls,
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool:
        """Check the type of a value."""
        ...

    @classmethod
    def validate(
        cls,
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool:
        """Validate a value."""
        ...

    @classmethod
    def is_valid(cls, value: Any) -> bool:
        """Tell whether a value is valid."""
        ...

    @classmethod
    def normalize(
        cls,
        value: Any,
        *,
        process_none: bool = False,
    ) -> Any:
        """Return the value that may be stored."""
        ...

    @classmethod
    def bool_or_raise_validate_error(
        cls,
        value: Any,
        problem: str,
        *,
        return_bool: bool = False,
    ) -> bool:
        """Report a rejection from inside `_validate`."""
        ...


@runtime_checkable
class SimpleConstantProtocol(
    SimpleConstantMembersProtocol,
    SimpleBaseProtocol,
    Protocol
):
    """The shape of a constant class: `_type`, `_default` and the five classmethods.

    Attributes:
        _type: The type of the value.
        _default: The default value.
    """


_DESIGN_NOTES = """
# SimpleConstantProtocol — The Shape of a Constant Class

## Purpose
The annotation of `cls` in the methods of `SimpleConstant` and in the functions of `_methods/`, so
they need not import the class. It extends `SimpleBaseProtocol` with `_type`, `_default` and the
five classmethods.
"""
