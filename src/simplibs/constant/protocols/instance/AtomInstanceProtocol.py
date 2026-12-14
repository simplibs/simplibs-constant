from typing import Protocol, Any, TYPE_CHECKING
from simplibs.base.protocols import InstanceBaseProtocol
# Outers
from ..classes import SimpleConstantProtocol
# Annotations
if TYPE_CHECKING:
    from . import SimpleInstanceLike


class AtomInstanceProtocol(
    InstanceBaseProtocol,
    SimpleConstantProtocol,
    Protocol
):
    """The shape of an atom: an instance that holds one value. For static typing only.

    `_root_value_setter` exists on the mutable variant only; an immutable instance has none, so code
    that calls it checks `_is_mutable` first.

    Attributes:
        _value: The stored value.
        _owner: The instance that contains this one; `UNSET` when there is none.
        _locked: The instance refuses writes.
    """

    # Not checkable at runtime, although the parent protocols are (the flag is inherited).
    _is_runtime_protocol = False

    _value: Any
    _owner: "SimpleInstanceLike"
    _locked: bool

    def _root_value_setter(
        self,
        value: Any,
        recalculate_up: bool = True,
    ) -> bool:
        """Store a value, recalculate the owner and tell whether the value changed.

        Only the mutable variant has it.
        """
        ...

    @property
    def value(self) -> Any:
        """The stored value."""
        ...

    @value.setter
    def value(self, new_value: Any) -> None:
        """Store a value."""
        ...

    @property
    def owner(self) -> "SimpleInstanceLike":
        """The instance that contains this one."""
        ...


_DESIGN_NOTES = """
# AtomInstanceProtocol — The Shape of an Atom

## Purpose
Describes the instances built on the atom class of `make_atom_class`: the three slots (`_value`,
`_owner`, `_locked`), the `value` and `owner` properties and `_root_value_setter`. The layers above
use it for their own instances.

## For Static Typing Only
It carries no `@runtime_checkable`. The parent protocols have it and the flag is inherited, so the class
sets `_is_runtime_protocol = False`; without that, `isinstance` would run and quietly give `False` for every
real instance (the protocol lists `__call__`, which comes from the protocol of the class and which an
instance does not have). Now `isinstance` raises `TypeError`. Use the protocol in annotations.

## Mutable and Immutable
One protocol describes both variants, so it lists `_root_value_setter`, which only the mutable variant
has. An immutable instance takes no write, so nothing calls the method on it; code that does
(a layer above storing a value) checks `_is_mutable` first.
"""
