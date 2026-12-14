from typing import Any, TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_type import _exception_info_for_type
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_type_is_not_empty(
    processed_type: Any,
    owner_class: "SimpleClassLike",
) -> None:
    """Check that `_type` is not an empty value.

    Args:
        processed_type: What `_type` holds.
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a failing value reaches the card
    if not processed_type:
        # 1.1 The facts for the message
        class_name, context, acceptable_definitions = _exception_info_for_type(owner_class)

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_TYPE_IS_EMPTY_ERROR",
            label="_type",
            value=processed_type,
            problem="The '_type' attribute evaluates to an empty value.",
            expected="A non-empty type, UnionType, or tuple of types.",
            how_to_fix=(
                "Define '_type' as a real type or a non-empty collection of types.",
                "Empty definitions cannot be validated or mapped.",
                "Update '_type' to reflect the actual allowed value structure.",
            ) + acceptable_definitions,
            context=context,
            exception=ValueError,
        )


_DESIGN_NOTES = """
# validate_type_is_not_empty — `_type` Is Not Empty

## Purpose
An empty tuple or other falsy value cannot describe the type of a value.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `CONSTANT_TYPE_IS_EMPTY_ERROR`. The fix asks for a type or a non-empty
tuple of types.
"""
