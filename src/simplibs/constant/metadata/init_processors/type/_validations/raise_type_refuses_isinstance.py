from typing import Any, NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Outers
from ....._tools import format_type_name
# Inners
from ._exception_info_for_type import _exception_info_for_type
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def raise_type_refuses_isinstance(
    member: Any,
    intercepted_exception: Exception,
    owner_class: "SimpleClassLike",
) -> NoReturn:
    """Raise the error for a type that `isinstance` cannot work with.

    Args:
        member: The type (a single type, or one member of a union or a tuple).
        intercepted_exception: What `isinstance` raised.
        owner_class: The declarative class that is being defined.
    """

    # 1. The facts for the message
    class_name, context, acceptable_definitions = _exception_info_for_type(owner_class)
    type_name = format_type_name(member)

    # 2. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_TYPE_NOT_VALID_ERROR",
        label="_type",
        value=member,
        problem=f"The type '{type_name}' cannot be used with 'isinstance' ({intercepted_exception}).",
        expected="A type that 'isinstance' accepts, because every value is checked with it.",
        how_to_fix=(
            "For 'typing.Any' use 'object': every value is an instance of it.",
            "For a 'Protocol' add the decorator '@runtime_checkable', or use a real class.",
            "A 'TypedDict' cannot be checked with 'isinstance': use 'dict'.",
            "Replace the type, or remove it from the union or the tuple.",
        ) + acceptable_definitions,
        context=context,
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_type_refuses_isinstance — A Type That `isinstance` Cannot Use

## Purpose
A constant checks every value with `isinstance(value, _type)`. Some objects are accepted by the
definition (they are classes, or members of a union) and fail only when a value arrives: `typing.Any`,
a `Protocol` that is not `@runtime_checkable`, a `TypedDict`. `process_type` tries `isinstance` once
for each type and each member of a union, so the error comes when the class is written.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError` and the same `error_name` as the other cards
about an unusable type, `CONSTANT_TYPE_NOT_VALID_ERROR`. The fix gives the replacement for each
case that is known.
"""
