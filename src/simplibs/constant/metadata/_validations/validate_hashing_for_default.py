from typing import TYPE_CHECKING
from simplibs.base.exceptions import SimpleInitializationError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetadataLike


def validate_hashing_for_default(
    meta: "SimpleMetadataLike",
) -> None:
    """Check that the default value can be hashed.

    Args:
        meta: The metadata of the constant class.
    """

    # 1. Try to hash the default
    try:
        hash(meta.default)
    except Exception as error:
        # 2. Not hashable: the card
        raise SimpleInitializationError(
            error_name="CONSTANT_META_UNHASHABLE_DEFAULT_ERROR",
            label="_default",
            expected="A hashable default value.",
            value=meta.default,
            problem=(
                f"An instance of '{meta.class_name}' cannot start with a "
                f"non-hashable default value."
            ),
            context=f"First instance of the constant class '{meta.class_name}'.",
            how_to_fix=(
                "Ensure that the default value is hashable.",
                "A value that cannot be hashed is a mutable one: every instance would receive the same object, "
                "so a change made through one instance would show in all the others and in the class.",
                "Examples of hashable values: int, float, str, tuple, frozenset.",
                "Examples of non-hashable values: list, dict, set, custom mutable objects.",
                "The class itself may declare such a type and default; only its instances need a hashable one.",
            ),
            exception=TypeError,
        ) from error


_DESIGN_NOTES = """
# validate_hashing_for_default — Instances Start With a Hashable Default

## Purpose
Every instance starts with the default of the class: the same object, not a copy. A mutable default
(a `list`) would then be shared by all instances and by the class, so `a.value.append(1)` would
change `b.value`. A value that can be hashed is, in practice, a value that cannot be changed in place,
so requiring it removes the problem for mutable and immutable instances alike.

## Where It Runs
Once per class, when the atom class is first made (`atom_class_mutable`, `atom_class_immutable`),
just before `make_atom_class`. A layer built on this library creates its inner values straight through
the atom classes, so a check in `build_profile` would miss them. The class itself stays free: a
constant class may declare `list` and `[]`, and `validate`, `is_valid` and `normalize` work on it.

## The Runtime Twin
The same rule holds for every value that is set later: see `CONSTANT_VALUE_NOT_HASHABLE_ERROR`.
A custom object that is hashable and mutable is not caught; that is a limit of the rule.

## Exception Card Design
Raises `SimpleInitializationError` with `exception=TypeError` and the error name
`CONSTANT_META_UNHASHABLE_DEFAULT_ERROR`. The original error is chained.

## Shared API
Part of `shared_api`, the list of what the layers built on this library may import.
"""
