from threading import RLock
from typing import TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.base import SimpleBaseMetadata, InstanceProfile
# Inners
from ._constants import VALIDATE_RETURN_HINT
from .metadata.init_processors.type import process_type
from .metadata.init_processors.default import process_default_for_constant
from .metadata.init_processors.methods import process_classmethod
from .metadata.atom_class import make_atom_class
from .metadata._validations import (
    validate_hashing_for_default,
    validate_default_is_accepted_by_rule,
)
# Annotations
if TYPE_CHECKING:
    from .protocols import SimpleConstantMetadataProtocol, AtomInstanceProtocol


_ATOM_CLASS_LOCK = RLock()
"""Guards the first making of an atom class, so two threads never make two."""


class SimpleConstantMetadata(SimpleBaseMetadata):
    """The metadata of a constant class: its type, default, rule and the two atom classes.

    Extends the base metadata. The atom classes are made on first use and then kept.
    """

    __slots__ = (
        "value_type",
        "default",
        "validate",
        "value_type_name",
        "is_constant",
        "_atom_class_mutable",
        "_atom_class_immutable",
    )

    def _process_user_data(self: "SimpleConstantMetadataProtocol") -> None:
        """Read and check `_type`, `_default` and `_validate` of the class."""

        # 1. A constant is always atomic
        self.is_constant = True

        # 2. The type of the value, and its name for messages
        self.value_type, self.value_type_name = process_type(
            owner_class=self.owner_class
        )

        # 3. The default value
        self.default = process_default_for_constant(
            default_type=self.value_type,
            owner_class=self.owner_class,
        )

        # 4. The rule `_validate`, verified against its contract; it has to accept the default
        self.validate = process_classmethod(
            method_name="_validate",
            expected_params=("cls", "value", "return_bool"),
            expected_args_params_count=2,
            expected_args_defaults=(),
            expected_kwargs_defaults={"return_bool": False},
            expected_return_type=bool | None,
            test_value=(self.default,),
            test_kwargs={"return_bool": True},
            return_hint=VALIDATE_RETURN_HINT,
            owner_class=self.owner_class,
            outcome_verifier=validate_default_is_accepted_by_rule,
        )

        # 5. The atom classes are made on first use
        self._atom_class_mutable = UNSET
        self._atom_class_immutable = UNSET

    def build_profile(
        self: "SimpleConstantMetadataProtocol",
        as_atom: bool,
        mutable: bool,
    ) -> InstanceProfile:
        """Build the profile of an instance of this constant.

        Args:
            as_atom: Ignored; a constant is always an atom.
            mutable: The instance may change.

        Returns:
            The profile of an atom.
        """

        # 1. The profile
        return InstanceProfile(
            is_atom=True,
            mutable=mutable,
            default=self.default,
            names_unique=True,
        )

    def instance_base_class(
        self: "SimpleConstantMetadataProtocol",
        profile: InstanceProfile,
    ) -> "AtomInstanceProtocol":
        """Choose the atom class by the mutability of the profile."""
        return self.atom_class_mutable if profile.mutable else self.atom_class_immutable

    @property
    def atom_class_mutable(self: "SimpleConstantMetadataProtocol") -> "AtomInstanceProtocol":
        """The atom class of mutable instances; made on first use."""

        # 1. Already made: no lock
        atom_class = self._atom_class_mutable
        if atom_class is UNSET:
            # 2. Made once, even when two threads arrive together
            with _ATOM_CLASS_LOCK:
                atom_class = self._atom_class_mutable
                if atom_class is UNSET:
                    validate_hashing_for_default(self)
                    atom_class = self._atom_class_mutable = make_atom_class(
                        self.owner_class.__metadata__
                    )
        return atom_class

    @property
    def atom_class_immutable(self: "SimpleConstantMetadataProtocol") -> "AtomInstanceProtocol":
        """The atom class of immutable instances; made on first use."""

        # 1. Already made: no lock
        atom_class = self._atom_class_immutable
        if atom_class is UNSET:
            # 2. Made once, even when two threads arrive together
            with _ATOM_CLASS_LOCK:
                atom_class = self._atom_class_immutable
                if atom_class is UNSET:
                    validate_hashing_for_default(self)
                    atom_class = self._atom_class_immutable = make_atom_class(
                        self.owner_class.__metadata__,
                        mutable=False,
                    )
        return atom_class


_DESIGN_NOTES = """
# SimpleConstantMetadata — What a Constant Class Knows

## Purpose
Adds the fields of a constant to the base metadata and implements the two hooks of the base layer.

## State

| Field | Holds |
| :---- | :---- |
| `value_type` | The type from `_type` (a type or a union) |
| `value_type_name` | The type as text, for messages |
| `default` | The default value |
| `validate` | The verified `_validate` classmethod |
| `is_constant` | `True` |
| `_atom_class_mutable`, `_atom_class_immutable` | The cached atom classes; `UNSET` until needed |

## Hooks of the Base Layer
`build_profile` returns the profile of an atom (`names_unique=True`: a constant has one node).
`instance_base_class` returns the atom class for the mutability of the profile.

## The Default and the Rule
The dry run of `_validate` uses the default as its test value, and `validate_default_is_accepted_by_rule`
ends the definition when the rule rejects it.

## Lazy Atom Classes
The atom classes are made on first access, not when the class is written, and each is kept in the
metadata afterwards. The metadata of a composite class follows the same pattern for its own classes.

## The Hashable Default
Just before an atom class is made, the default is checked for hashing (`validate_hashing_for_default`), for
mutable and immutable instances alike. Layers built on this library reach the atom classes directly, so
this is the one place every instance passes. The class itself may still declare `list` and `[]`.

## The Lock
The first access takes a lock and checks again (double-checked): a second thread that arrives while the
class is being made waits and then uses the same class. After that the property reads the cached class
without any lock. The lock is re-entrant and shared by all constant classes; it is held only while a class
is made, once per class and variant.
"""
