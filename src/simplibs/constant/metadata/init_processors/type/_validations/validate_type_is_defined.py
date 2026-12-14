from typing import Any, TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.base.exceptions import SimpleDefinitionError
# Inners
from ._exception_info_for_type import _exception_info_for_type
# Annotations
if TYPE_CHECKING:
    from .....protocols import SimpleClassLike


def validate_type_is_defined(
    attribute_value: Any,
    owner_class: "SimpleClassLike",
) -> None:
    """Check that the class defines `_type`.

    Args:
        attribute_value: What `_type` holds (`UNSET` when not defined).
        owner_class: The declarative class that is being defined.
    """

    # 1. Only a failing value reaches the card
    if attribute_value is UNSET:
        # 1.1 The facts for the message
        class_name, context, acceptable_definitions = _exception_info_for_type(owner_class)

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_TYPE_NOT_DEFINED_ERROR",
            label="_type",
            value=attribute_value,
            problem=f"The class '{class_name}' does not define the required '_type' attribute.",
            expected="A concrete type definition.",
            how_to_fix=(
                f"Define '_type' inside class '{class_name}'.",
                "The type must match the value structure represented by the class.",
            ) + acceptable_definitions,
            context=context,
            exception=AttributeError,
        )


_DESIGN_NOTES = """
# validate_type_is_defined — `_type` Is Defined

## Purpose
First check of `process_type`: a constant has no meaning without the type of its value.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=AttributeError`, so a plain `except AttributeError`
catches it as well. `error_name` is `CONSTANT_TYPE_NOT_DEFINED_ERROR`. The fix lists the accepted
ways to define `_type`.
"""
