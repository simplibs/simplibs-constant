from typing import Any, TYPE_CHECKING
from types import NoneType
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_type import _exception_info_for_type
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_type_is_not_none(
    value_type: Any,
    owner_class: "SimpleClassLike",
) -> None:
    """Check that `_type` is neither the literal `None` nor `NoneType`.

    Args:
        value_type: What `_type` holds.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a failing value reaches the card
    if value_type is None or value_type is NoneType:
        # 1.1 The facts for the message
        class_name, context, acceptable_definitions = _exception_info_for_type(owner_class)

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_TYPE_IS_NONE_ERROR",
            label="_type",
            value=value_type,
            problem="The '_type' attribute is None or NoneType.",
            expected="A concrete type or a UnionType.",
            how_to_fix=(
                "Replace None or NoneType with a real type.",
                "A constant always holds a value, so the absence of a value cannot be its type.",
                "Neither literal None nor NoneType can serve as a type definition.",
            ) + acceptable_definitions,
            context=context,
            exception=TypeError,
        )


_DESIGN_NOTES = """
# validate_type_is_not_none — `_type` Is Not None

## Purpose
Neither literal `None` nor `NoneType` is a type that a constant can have: a constant never holds `None`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_TYPE_IS_NONE_ERROR`. The fix says that the absence of a value cannot be a type.
"""
