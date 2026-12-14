from typing import Protocol
from simplibs.base.protocols import SimpleInstanceBaseProtocol
# Inners
from .AtomInstanceProtocol import AtomInstanceProtocol


class SimpleConstantInstanceProtocol(
    AtomInstanceProtocol,
    SimpleInstanceBaseProtocol,
    Protocol
):
    """The shape of an instance made by calling a constant class: an atom with the base markers.

    For static typing only: it carries no `@runtime_checkable`, and `isinstance` raises `TypeError`.
    """

    # The flag of the parent protocols is inherited; this switches it off.
    _is_runtime_protocol = False
