from typing import Any, TYPE_CHECKING
from types import NoneType
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_type import _exception_info_for_type
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_type_from_tuple_is_not_none(
    inner_type: Any,
    type_tuple: tuple[Any, ...],
    owner_class: "SimpleClassLike",
) -> None:
    """Check that a `_type` tuple does not contain `None` or `NoneType`.

    Args:
        inner_type: One item of the tuple.
        type_tuple: The whole tuple.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a failing value reaches the card
    if inner_type is None or inner_type is NoneType:
        # 1.1 The facts for the message
        class_name, context, acceptable_definitions = _exception_info_for_type(owner_class)

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_TYPE_TUPLE_CONTAINS_NONE_ERROR",
            label="_type",
            value=type_tuple,
            problem="The '_type' tuple contains None or NoneType.",
            expected="A real type or class reference.",
            how_to_fix=(
                "Remove None or NoneType from the tuple.",
                "A constant always holds a value, so the absence of a value cannot be one of its types.",
                "Use only real, concrete types in the tuple.",
            ) + acceptable_definitions,
            context=context,
            exception=TypeError,
        )


_DESIGN_NOTES = """
# validate_type_from_tuple_is_not_none — No None or NoneType in a Type Tuple

## Purpose
Called for every item of a `_type` tuple.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_TYPE_TUPLE_CONTAINS_NONE_ERROR`. The fix says that the absence of a value cannot be one of the types.
"""
