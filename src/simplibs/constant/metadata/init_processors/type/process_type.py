import sys
from typing import Any, TYPE_CHECKING, Union, get_args, get_origin
from types import NoneType, UnionType
from functools import reduce
from operator import or_
from simplibs.sentinels import UNSET
# Outers
from ...._tools import format_type_name
# Inners
from ._validations import (
    validate_type_is_defined,
    validate_type_is_not_none,
    validate_type_is_not_empty,
    raise_validate_type_is_not_valid,
    validate_type_from_tuple_is_not_none,
    validate_type_tuple_is_not_nested,
    raise_union_type_contain_none,
    raise_type_refuses_isinstance,
)
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


_PROBE = object()
"""A value to try `isinstance` with."""


def _check_isinstance(
    member: Any,
    owner_class: "SimpleClassLike",
) -> None:
    """Try `isinstance` with the type once; a type that refuses it ends in the card."""
    try:
        isinstance(_PROBE, member)
    except Exception as e:
        raise_type_refuses_isinstance(member, e, owner_class)


def process_type(
    owner_class: "SimpleClassLike",
) -> tuple[type | UnionType, str]:
    """Read and check the `_type` of a constant class.

    Args:
        owner_class: The constant class.

    Returns:
        The type (a type or a `UnionType`) and its name as text.
    """

    # 1. What the class declares
    raw_type = getattr(owner_class, "_type", UNSET)

    # 2. Missing, `None`, `NoneType` or empty: the card
    if raw_type is UNSET or not raw_type or raw_type is NoneType:
        validate_type_is_defined(raw_type, owner_class)
        validate_type_is_not_none(raw_type, owner_class)
        validate_type_is_not_empty(raw_type, owner_class)

    # 3. `typing.Union[...]` (and `Optional[...]`) becomes the union `a | b` on every Python.
    # Python 3.14 makes `typing.Union[...]` the union itself, so only 3.11 to 3.13 have anything to turn here
    # (the pyproject leaves this `if` out of the coverage for that reason).
    if sys.version_info < (3, 14) and not isinstance(raw_type, UnionType) and get_origin(raw_type) is Union:
        try:
            raw_type = reduce(or_, get_args(raw_type))
        except TypeError:
            raise_validate_type_is_not_valid(raw_type, owner_class)

    # 4. A single type
    if isinstance(raw_type, type):
        _check_isinstance(raw_type, owner_class)
        return raw_type, format_type_name(raw_type)

    # 5. A union: no `NoneType` in it, and only classes that `isinstance` accepts
    if isinstance(raw_type, UnionType):
        # 5.1 `NoneType` among the members
        if NoneType in raw_type.__args__:
            raise_union_type_contain_none(owner_class)

        # 5.2 A member that is not a class (`list[int]`), which `isinstance` would refuse
        if not all(isinstance(member, type) for member in raw_type.__args__):
            raise_validate_type_is_not_valid(raw_type, owner_class)

        # 5.3 Every member must work with `isinstance` (`Any`, a non-runtime `Protocol`, a `TypedDict`)
        for member in raw_type.__args__:
            _check_isinstance(member, owner_class)

        # 5.4 The union
        return raw_type, format_type_name(raw_type)

    # 6. A flat tuple of types, turned into a union
    if isinstance(raw_type, tuple):
        valid_types = []
        for inner_type in raw_type:
            # 6.1 A nested tuple, `None` or `NoneType`: the card
            if isinstance(inner_type, tuple) or inner_type is None or inner_type is NoneType:
                validate_type_tuple_is_not_nested(inner_type, raw_type, owner_class)
                validate_type_from_tuple_is_not_none(inner_type, raw_type, owner_class)

            # 6.2 Anything else that is not a class: the card
            elif not isinstance(inner_type, type):
                raise_validate_type_is_not_valid(inner_type, owner_class)

            # 6.3 A class that `isinstance` refuses
            else:
                _check_isinstance(inner_type, owner_class)

            valid_types.append(inner_type)

        # 6.4 One type stays a type, several become a union
        final_type = reduce(or_, valid_types)
        return final_type, format_type_name(final_type)

    # 7. Anything else
    raise_validate_type_is_not_valid(raw_type, owner_class)


_DESIGN_NOTES = """
# process_type — The Type of a Constant

## Purpose
Turns `_type` in any of its three forms (`int`, `int | str`, `(int, str)`) into one type that
`isinstance` accepts, together with a text for messages.

## `typing.Union` on Every Python
`Union[int, str]` is turned into `int | str` (since Python 3.14 they are the same object anyway), so the
form works the same everywhere. `Optional[int]` becomes `int | None` and is refused like any union with `None`.

## `isinstance` Is Tried Once per Type
Each type and each member of a union is tried with `isinstance(object(), member)` when the class is
written. `typing.Any`, a `Protocol` that is not `@runtime_checkable` and a `TypedDict` pass the form checks
but would fail at the first value; here they end in a card with the replacement (`Any` → `object`).
The cost is one `isinstance` per type, a fraction of a microsecond.

## No `None` Anywhere
`None` and `NoneType` are refused in all three forms (a single type, a union, a tuple), because a
constant never holds `None`. Every member has to be a class, so that `isinstance` can use the result.

## Shared API
Part of `shared_api`, the list of what the layers built on this library may import.

"""
