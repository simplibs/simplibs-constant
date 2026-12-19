from typing import Protocol, Any, TYPE_CHECKING
from simplibs.base.protocols import InstanceBaseProtocol
# Outers
from ..classes import SimpleConstantMembersProtocol
# Annotations
if TYPE_CHECKING:
    from . import SimpleInstanceLike


class AtomInstanceProtocol(
    InstanceBaseProtocol,
    SimpleConstantMembersProtocol,
    Protocol
):
    """The shape of an atom: an instance that holds one value. For static typing only.

    `_plan_down` exists on the mutable variant only; an immutable instance has none, so code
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

    def _plan_down(self, value: Any, pairs: list) -> None:
        """Add the write of a value to the list of requested writes. Mutable variant only."""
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
`_owner`, `_locked`), the `value` and `owner` properties and `_plan_down`. The layers above
use it for their own instances.

## For Static Typing Only
It carries no `@runtime_checkable`. The parent protocols have it and the flag is inherited, so the class
sets `_is_runtime_protocol = False`: `isinstance` raises `TypeError` instead of answering something that proves
little for slots and properties. Use the protocol in annotations.

## Members Without the Call
It is built on `SimpleConstantMembersProtocol`, the members that a constant class and its instance share. The
call of the class is not among them: an instance of a constant cannot be called, so a shape that asked for a
call could never be met by a real instance.

## Mutable and Immutable
One protocol describes both variants, so it lists `_plan_down`, which only the mutable variant
has. An immutable instance takes no write, so nothing calls the method on it; code that does
(a layer above storing a value) checks `_is_mutable` first.
"""
